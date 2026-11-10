"""Индекс Базы (производный): SQLite + полнотекстовый поиск FTS5 + таблицы сущностей, собранные из журнала событий.

Пересобирается с нуля командой `tools/factory base rebuild` (файл .cache/base.sqlite можно удалить в любой момент).
Порядок применения — порядок записи в журнал; исправленное событие (на него ссылается чьё-то `supersedes`) в поиск и
таблицы сущностей не попадает, но остаётся в таблице events с пометкой superseded_by.
"""
from __future__ import annotations

import json
import threading
import re
import sqlite3
from typing import Any

from .events import iter_events
from .paths import INDEX_FILE

SCHEMA = """
CREATE TABLE events (id TEXT PRIMARY KEY, type TEXT, time TEXT, actor TEXT, workspace TEXT, subject TEXT,
  data TEXT, refs TEXT, supersedes TEXT, source TEXT, file TEXT, line INTEGER, superseded_by TEXT);
CREATE INDEX ev_type ON events(type); CREATE INDEX ev_subject ON events(subject);
CREATE VIRTUAL TABLE fts USING fts5(id UNINDEXED, type UNINDEXED, subject UNINDEXED, text, tokenize='unicode61');
CREATE TABLE styles (id TEXT PRIMARY KEY, name TEXT, engine TEXT, author TEXT, version INTEGER, params TEXT, workspace TEXT);
CREATE TABLE style_patterns (style TEXT, pattern TEXT, role TEXT, PRIMARY KEY (style, pattern));
CREATE TABLE patterns (id TEXT PRIMARY KEY, name TEXT, description TEXT, status TEXT, params TEXT);
CREATE TABLE refs (id TEXT PRIMARY KEY, url TEXT, platform TEXT, author TEXT, path TEXT);
CREATE TABLE projects (id TEXT PRIMARY KEY, name TEXT, style TEXT, workspace TEXT);
CREATE TABLE videos (id TEXT PRIMARY KEY, title TEXT, project TEXT, last_version TEXT, last_path TEXT);
CREATE TABLE rules (id TEXT PRIMARY KEY, text TEXT, scope TEXT, check_spec TEXT, status TEXT, proposed TEXT, decided TEXT, reason TEXT);
CREATE TABLE errors (id TEXT PRIMARY KEY, symptom TEXT, cause TEXT, fix TEXT, time TEXT);
CREATE TABLE feedback (event TEXT PRIMARY KEY, subject TEXT, kind TEXT, quote TEXT, time TEXT);
CREATE TABLE style_refs (style TEXT, ref TEXT, PRIMARY KEY (style, ref));
CREATE TABLE shelf_refs (shelf TEXT, ref TEXT, PRIMARY KEY (shelf, ref));
CREATE TABLE shots (id TEXT PRIMARY KEY, ref TEXT, n INTEGER, t_from REAL, t_to REAL, keyframe TEXT, motion TEXT);
CREATE TABLE edits (event TEXT PRIMARY KEY, element TEXT, element_type TEXT, prop TEXT, before TEXT, after TEXT, style TEXT, platform TEXT, t REAL, time TEXT);
"""


def _texts(v: Any) -> list[str]:
    if isinstance(v, str):
        return [v]
    if isinstance(v, dict):
        return [t for x in v.values() for t in _texts(x)]
    if isinstance(v, list):
        return [t for x in v for t in _texts(x)]
    return []


def _apply(c: sqlite3.Connection, ev: dict[str, Any]) -> None:
    """Обновить таблицы сущностей по одному событию."""
    t, s, d = ev["type"], ev["subject"], ev["data"]
    j = lambda x: json.dumps(x, ensure_ascii=False)  # noqa: E731
    if t == "style.created":
        c.execute("INSERT OR REPLACE INTO styles VALUES (?,?,?,?,?,?,?)",
                  (s, d["name"], d["engine"], d["author"], d.get("version", 1), j(d.get("params", {})), ev["workspace"]))
    elif t == "style.versioned":
        c.execute("UPDATE styles SET version=?, params=json_patch(params, ?) WHERE id=?", (d["version"], j(d["params"]), s))
    elif t == "style.renamed":  # новое имя от пользователя; старые остаются псевдонимами — по ним находятся рецепт и ролики
        row = c.execute("SELECT name, params FROM styles WHERE id = ?", (s,)).fetchone()
        if row:
            params = json.loads(row[1] or "{}")
            params["aliases"] = [a for a in [*params.get("aliases", []), row[0]] if a != d["name"]]
            c.execute("UPDATE styles SET name = ?, params = ? WHERE id = ?", (d["name"], j(params), s))
    elif t == "style.pattern_linked":
        c.execute("INSERT OR REPLACE INTO style_patterns VALUES (?,?,?)", (s, d["pattern"], d["role"]))
    elif t == "pattern.defined":
        c.execute("INSERT OR REPLACE INTO patterns VALUES (?,?,?,?,?)", (s, d["name"], d["description"], d["status"], j(d.get("params", {}))))
    elif t == "pattern.status_changed":
        c.execute("UPDATE patterns SET status=? WHERE id=?", (d["status"], s))
    elif t == "reference.added":
        c.execute("INSERT OR REPLACE INTO refs VALUES (?,?,?,?,?)", (s, d["url"], d["platform"], d["author"], d["path"]))
        for r in ev.get("refs", []):
            if r.startswith("style:"):
                c.execute("INSERT OR IGNORE INTO style_refs VALUES (?,?)", (r, s))
            elif r.startswith("shelf:"):  # полка Студии (вкладка YouTube), не стиль
                c.execute("INSERT OR IGNORE INTO shelf_refs VALUES (?,?)", (r, s))
    elif t == "shot.detected":
        ref, _, n = s.removeprefix("shot:").rpartition("#")
        c.execute("INSERT OR REPLACE INTO shots VALUES (?,?,?,?,?,?,?)",
                  (s, ref, int(n), d["from"], d["to"], d["keyframe"], j(d.get("motion"))))
    elif t == "project.created":
        c.execute("INSERT OR REPLACE INTO projects VALUES (?,?,?,?)", (s, d["name"], d["style"], ev["workspace"]))
    elif t == "video.created":
        c.execute("INSERT OR IGNORE INTO videos (id, title, project) VALUES (?,?,?)", (s, d["title"], d["project"]))
    elif t == "video.version_rendered":
        c.execute("INSERT OR IGNORE INTO videos (id) VALUES (?)", (s,))
        c.execute("UPDATE videos SET last_version=?, last_path=? WHERE id=?", (d["version"], d["path"], s))
    elif t == "rule.proposed":
        c.execute("INSERT OR REPLACE INTO rules VALUES (?,?,?,?,?,?,?,?)",
                  (s, d["text"], d["scope"], j(d["check"]), "proposed", ev["id"], None, None))
    elif t in ("rule.approved", "rule.rejected"):
        c.execute("UPDATE rules SET status=?, decided=?, reason=? WHERE id=?",
                  ("approved" if t == "rule.approved" else "rejected", ev["id"], d.get("reason"), d["rule"]))
    elif t == "error.found":
        c.execute("INSERT OR REPLACE INTO errors VALUES (?,?,?,?,?)", (s, d["symptom"], d["cause"], d["fix"], ev["time"]))
    elif t == "feedback.said":
        c.execute("INSERT OR REPLACE INTO feedback VALUES (?,?,?,?,?)", (ev["id"], s, d["kind"], d["quote"], ev["time"]))
    elif t == "edit.made":
        ctx = d["context"]
        c.execute("INSERT OR REPLACE INTO edits VALUES (?,?,?,?,?,?,?,?,?,?)",
                  (ev["id"], d["element"], d["element_type"], d["prop"], j(d["before"]), j(d["after"]),
                   ctx.get("style"), ctx.get("platform"), ctx.get("t"), ev["time"]))


_REBUILD_LOCK = threading.Lock()  # Студия обрабатывает запросы в потоках: два rebuild в одном процессе писали в один tmp (10.11)


def rebuild() -> dict[str, int]:
    """Собрать индекс с нуля. Возвращает число событий по типам."""
    with _REBUILD_LOCK:
        return _rebuild()


def _rebuild() -> dict[str, int]:
    INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)
    import os  # своё временное имя у каждого процесса: Студия и команды пересобирали в один файл одновременно (disk I/O error, 6.11)
    tmp = INDEX_FILE.with_suffix(f".{os.getpid()}.tmp")
    tmp.unlink(missing_ok=True)
    c = sqlite3.connect(tmp)
    c.executescript(SCHEMA)
    counts: dict[str, int] = {}
    evs = list(iter_events())  # журнал читается один раз
    superseded = {ev["supersedes"] for ev, _, _ in evs if ev.get("supersedes")}
    for ev, fname, line in evs:
        c.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,?,?,?,NULL)",
                  (ev["id"], ev["type"], ev["time"], ev["actor"], ev["workspace"], ev["subject"],
                   json.dumps(ev["data"], ensure_ascii=False), json.dumps(ev.get("refs", []), ensure_ascii=False),
                   ev.get("supersedes"), ev.get("source"), fname, line))
        if ev.get("supersedes"):
            c.execute("UPDATE events SET superseded_by=? WHERE id=?", (ev["id"], ev["supersedes"]))
        if ev["id"] not in superseded:  # исправленное событие остаётся в журнале и в events, но не в поиске и таблицах
            c.execute("INSERT INTO fts VALUES (?,?,?,?)", (ev["id"], ev["type"], ev["subject"], " ".join(_texts(ev["data"]))))
            _apply(c, ev)
        counts[ev["type"]] = counts.get(ev["type"], 0) + 1
    c.commit()
    c.close()
    tmp.replace(INDEX_FILE)
    return counts


def connect() -> sqlite3.Connection:
    if not INDEX_FILE.exists():
        rebuild()
    c = sqlite3.connect(INDEX_FILE)
    c.row_factory = sqlite3.Row
    return c


def search(query: str, limit: int = 20, type_: str | None = None) -> list[dict[str, Any]]:
    """Полнотекстовый поиск: каждое слово ищется по началу (плашк* найдёт «плашки», «плашка»)."""
    words = re.findall(r"\w+", query.lower())
    if not words:
        return []
    match = " ".join(f'"{w}"*' for w in words)
    sql = ("SELECT f.id, f.type, f.subject, snippet(fts, 3, '[', ']', '…', 12) AS snip, e.time FROM fts f "
           "JOIN events e ON e.id = f.id WHERE fts MATCH ?")
    args: list[Any] = [match]
    if type_:
        sql += " AND f.type = ?"
        args.append(type_)
    sql += " ORDER BY rank LIMIT ?"
    args.append(limit)
    with connect() as c:
        return [dict(r) for r in c.execute(sql, args)]


def rules(status: str | None = None) -> list[dict[str, Any]]:
    with connect() as c:
        if status:
            return [dict(r) for r in c.execute("SELECT * FROM rules WHERE status=? ORDER BY id", (status,))]
        return [dict(r) for r in c.execute("SELECT * FROM rules ORDER BY id")]


def stats() -> dict[str, Any]:
    with connect() as c:
        out: dict[str, Any] = {"events": c.execute("SELECT count(*) FROM events").fetchone()[0]}
        for tbl in ("styles", "patterns", "refs", "projects", "videos", "rules", "errors", "feedback", "edits"):
            out[tbl] = c.execute(f"SELECT count(*) FROM {tbl}").fetchone()[0]  # noqa: S608 — имена таблиц свои
        out["rules_by_status"] = dict(c.execute("SELECT status, count(*) FROM rules GROUP BY status").fetchall())
        return out
