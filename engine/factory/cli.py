"""Команды завода `factory` (Click). Список и правила: knowledge/architecture/cli-v1.md.

Общее: --json печатает отчёт {command, ok, outputs, events, seconds, warnings}; коды выхода 0 успех, 1 ошибка,
2 проверка не пройдена, 3 нужен «да» на трату. Удалений нет.
"""
from __future__ import annotations

import json
import sys
import time
from typing import Any

import click

from . import events as ev_mod


class Report:
    """Отчёт команды: печатается текстом или JSON (--json)."""

    def __init__(self, command: str, as_json: bool):
        self.data: dict[str, Any] = {"command": command, "ok": True, "outputs": [], "events": [], "warnings": []}
        self.as_json = as_json
        self.t0 = time.monotonic()

    def say(self, text: str) -> None:
        if not self.as_json:
            click.echo(text)

    def done(self, code: int = 0) -> None:
        self.data["seconds"] = round(time.monotonic() - self.t0, 2)
        self.data["ok"] = code == 0
        if self.as_json:
            click.echo(json.dumps(self.data, ensure_ascii=False, indent=1))
        sys.exit(code)


json_opt = click.option("--json", "as_json", is_flag=True, help="отчёт в JSON")


@click.group(help="Контент-завод: База и конвейер. Подробно: knowledge/architecture/cli-v1.md")
def main() -> None:
    pass


@main.group(help="База: журнал событий, индекс, поиск, правила")
def base() -> None:
    pass


@base.command("add", help="Записать событие(я) из JSON/JSONL-файла или stdin (-), с проверкой схемы")
@click.argument("src", type=click.File("r"))
@json_opt
def base_add(src, as_json: bool) -> None:
    rep = Report("base add", as_json)
    text = src.read().strip()
    items = [json.loads(text)] if text.startswith("{") and "\n{" not in text else [json.loads(x) for x in text.splitlines() if x.strip()]
    for item in items:
        try:
            ev_mod.append(item)
        except ev_mod.EventError as e:
            rep.data["warnings"].append(str(e))
            rep.say(f"ОТКЛОНЕНО {item.get('id', '?')}: {e}")
            rep.done(1)
        rep.data["events"].append(item["id"])
        rep.say(f"записано {item['id']} {item['type']} {item['subject']}")
    rep.done(0)


@base.command("rebuild", help="Пересобрать индекс (SQLite + поиск) из журнала с нуля")
@json_opt
def base_rebuild(as_json: bool) -> None:
    from . import index
    rep = Report("base rebuild", as_json)
    counts = index.rebuild()
    rep.data["counts"] = counts
    rep.say(f"индекс собран: {sum(counts.values())} событий")
    for t, n in sorted(counts.items()):
        rep.say(f"  {t}: {n}")
    rep.done(0)


@base.command("search", help="Поиск по базе (по началу слов): tools/factory base search \"плашки лесенкой\"")
@click.argument("query")
@click.option("--type", "type_", help="только события этого типа, например rule.proposed")
@click.option("--limit", default=20, show_default=True)
@json_opt
def base_search(query: str, type_: str | None, limit: int, as_json: bool) -> None:
    from . import index
    rep = Report("base search", as_json)
    hits = index.search(query, limit=limit, type_=type_)
    rep.data["hits"] = hits
    for h in hits:
        rep.say(f"{h['time'][:10]}  {h['type']:<22} {h['subject']:<40} {h['snip']}")
    rep.say(f"найдено: {len(hits)}")
    rep.done(0)


@base.command("stats", help="Сколько чего в базе")
@json_opt
def base_stats(as_json: bool) -> None:
    from . import index
    rep = Report("base stats", as_json)
    st = index.stats()
    rep.data["stats"] = st
    for k, v in st.items():
        rep.say(f"{k}: {v}")
    rep.done(0)


@base.command("rules", help="Правила: все или по статусу (--pending = ждут утверждения)")
@click.option("--pending", is_flag=True)
@click.option("--status", type=click.Choice(["proposed", "approved", "rejected"]))
@json_opt
def base_rules(pending: bool, status: str | None, as_json: bool) -> None:
    from . import index
    rep = Report("base rules", as_json)
    rows = index.rules("proposed" if pending else status)
    rep.data["rules"] = rows
    for r in rows:
        rep.say(f"{r['id']}  [{r['status']}]  {r['scope']}  {r['text']}")
    rep.say(f"всего: {len(rows)}")
    rep.done(0)


@base.command("rule", help="Решение пользователя по правилу: tools/factory base rule approve rule:0001")
@click.argument("decision", type=click.Choice(["approve", "reject"]))
@click.argument("rule_id")
@click.option("--reason", default="", help="почему (для reject обязательно)")
@click.option("--by", "actor", default="user", show_default=True, help="кто решил (user — решение пользователя)")
@json_opt
def base_rule(decision: str, rule_id: str, reason: str, actor: str, as_json: bool) -> None:
    from . import index
    rep = Report("base rule", as_json)
    found = [r for r in index.rules() if r["id"] == rule_id]
    if not found:
        rep.say(f"нет правила {rule_id}")
        rep.done(1)
    if found[0]["status"] != "proposed":
        rep.say(f"{rule_id} уже {found[0]['status']}")
        rep.done(1)
    if decision == "reject" and not reason:
        rep.say("для отклонения нужна причина: --reason")
        rep.done(1)
    data = {"rule": rule_id} if decision == "approve" else {"rule": rule_id, "reason": reason}
    e = ev_mod.emit(f"rule.{'approved' if decision == 'approve' else 'rejected'}", rule_id, data,
                    actor=actor, refs=[found[0]["proposed"]])
    index.rebuild()
    rep.data["events"].append(e["id"])
    rep.say(f"{rule_id}: {'утверждено' if decision == 'approve' else 'отклонено'} ({e['id']})")
    rep.done(0)


@base.command("import", help="Перенос старого знания: без --commit — в отстойник base/staging/ и сводка; с --commit — в журнал")
@click.argument("sources", nargs=-1)
@click.option("--commit", "do_commit", is_flag=True, help="перенести подготовленное из отстойника в журнал")
@json_opt
def base_import(sources: tuple[str, ...], do_commit: bool, as_json: bool) -> None:
    from . import importers, index
    rep = Report("base import", as_json)
    names = list(sources) or list(importers.SOURCES)
    unknown = [n for n in names if n not in importers.SOURCES]
    if unknown:
        rep.say(f"нет таких источников: {unknown}; есть: {list(importers.SOURCES)}")
        rep.done(1)
    summary: dict[str, Any] = {}
    bad = 0
    for n in names:
        if do_commit:
            w, s = importers.commit(n)
            summary[n] = {"written": w, "skipped": s}
            rep.say(f"{n:<10} записано {w}, уже было {s}")
        else:
            path, counts, errors = importers.stage(n)
            summary[n] = {"counts": counts, "errors": errors[:5], "file": str(path)}
            bad += len(errors)
            line = f"{n:<10} {sum(counts.values()):>4} событий  " + ", ".join(f"{t} {c}" for t, c in sorted(counts.items()))
            rep.say(line + (f"  ОШИБОК СХЕМЫ: {len(errors)}" if errors else ""))
            for e in errors[:3]:
                rep.say(f"    {e}")
    rep.data["summary"] = summary
    if do_commit:
        index.rebuild()
    rep.done(1 if bad else 0)


@main.command("fetch", help="Скачать ролик по ссылке и разложить по дверям: референс → library/refs/<площадка>/<автор>/…")
@click.argument("url")
@click.option("--as", "as_", type=click.Choice(["ref", "source"]), default="ref", show_default=True)
@click.option("--style", help="к какому стилю относится реф, например style:kak-nata")
@click.option("--project", help="проект для исходника (--as source)")
@click.option("--cookies-from", help="взять вход из браузера (safari/chrome) — нужно для Instagram")
@click.option("--dry-run", is_flag=True, help="только показать, куда ляжет")
@json_opt
def fetch_cmd(url: str, as_: str, style: str | None, project: str | None, cookies_from: str | None, dry_run: bool,
              as_json: bool) -> None:
    from . import fetch as F
    rep = Report("fetch", as_json)
    try:
        res = F.fetch(url, as_=as_, style=style, project=project, cookies_from=cookies_from, dry_run=dry_run)
    except F.FetchError as e:
        rep.data["warnings"].append(str(e))
        rep.say(f"не скачалось: {e}")
        rep.done(1)
    rep.data.update(res)
    if res.get("event"):
        rep.data["events"].append(res["event"])
        rep.data["outputs"].append(res["path"])
    rep.say(f"{res['platform']} / {res['author']}: {res.get('title')} ({res.get('duration')} с)")
    rep.say(res.get("skipped") or ("пробный запуск: " if dry_run else "скачано: ") + res["folder"])
    rep.done(0)


if __name__ == "__main__":
    main()
