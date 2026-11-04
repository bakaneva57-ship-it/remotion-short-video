"""API Студии (FastAPI): чтение Базы, решения по правилам, очередь и шаги конвейера, Входящие (скачать по ссылке, папки
с телефона), Медиатека (вставки, шрифты, рефы); отдаёт собранный интерфейс engine/studio/dist.

Запуск: `tools/factory studio` → http://127.0.0.1:8765 . Только локально (Mac); переезд на сервер — роадмап Д6.
Архитектура: knowledge/architecture/studio-v0.2.md. Писать в Базу — только через events (как и команды).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import events as E
from . import index
from . import engines as ENG
from .paths import BASE, ENGINE, EXCHANGE, KNOWLEDGE, LIBRARY
from .util import VIDEO_EXT, in_cloud, mtime_iso

DIST = ENGINE.parent / "studio" / "dist"
INCOMING = EXCHANGE / "входящие"  # клипы с телефона (iCloud «Монтаж-обмен»)
INSERTS = ENGINE / "public" / "assets" / "library"  # библиотека вставок, каталог data/library.json
FONTS = LIBRARY / "fonts"
FONT_EXT = [".otf", ".ttf", ".woff2", ".woff"]  # порядок = какой формат брать, если есть несколько
# адреса файлов, которые Студия может показать: только эти папки (всё остальное — 404)
SERVED = {"base": BASE / "images", "inserts": INSERTS, "fonts": FONTS}

app = FastAPI(title="Студия контент-завода")


def _rows(sql: str, *args: Any) -> list[dict[str, Any]]:
    with index.connect() as c:
        return [dict(r) for r in c.execute(sql, args)]


def _fresh() -> None:
    """Пересобрать индекс, если журнал менялся (команды в терминале пишут в Базу параллельно со Студией)."""
    sig = json.dumps(E.journal().signature())
    if getattr(_fresh, "sig", None) != sig:
        index.rebuild()
        _fresh.sig = sig  # type: ignore[attr-defined]


def _keyframes(ref_ids: list[str], limit: int) -> list[dict[str, Any]]:
    if not ref_ids:
        return []
    marks = ",".join("?" * len(ref_ids))
    return _rows(f"SELECT ref, n, keyframe, t_from, t_to FROM shots WHERE ref IN ({marks}) ORDER BY ref, n LIMIT ?",  # noqa: S608
                 *ref_ids, limit)


@app.get("/api/overview")
def overview() -> dict[str, Any]:
    _fresh()
    return {
        "stats": index.stats(),
        "pending_rules": index.rules("proposed"),
        "jobs": [e for e in E.find(("job.started", "job.finished", "job.failed"))][-8:][::-1],
        "recent": _rows("SELECT id, type, subject, time, data FROM events WHERE superseded_by IS NULL "
                        "AND type NOT LIKE 'job.%' AND actor NOT LIKE 'import:%' ORDER BY rowid DESC LIMIT 8"),
    }


def _plain(text: str | None) -> str:
    """Текст из паспорта без разметки Markdown: [слово](путь) → слово, без звёздочек и обратных кавычек."""
    import re
    return re.sub(r"[*`]", "", re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text or "")).strip()


_VIDEOS_SQL = ("SELECT v.id, v.title, v.project, p.name AS project_name, v.last_version, "
               "(SELECT max(time) FROM events e WHERE e.subject = v.id AND e.superseded_by IS NULL) AS changed, "
               "(SELECT count(*) FROM feedback f WHERE f.subject = v.id) AS feedback, "
               "(SELECT quote FROM feedback f WHERE f.subject = v.id ORDER BY time DESC LIMIT 1) AS last_feedback "
               "FROM videos v LEFT JOIN projects p ON p.id = v.project")


@app.get("/api/desk")
def desk() -> dict[str, Any]:
    """Стол: ролики в работе, что ждёт решения пользователя, что делает завод — без служебных подробностей."""
    from . import queue
    _fresh()
    jobs = E.find(("job.started", "job.finished", "job.failed"))
    last: dict[str, dict] = {}
    for j in jobs:  # последнее состояние каждой задачи
        last[j["subject"]] = j
    failed = [j for j in last.values() if j["type"] == "job.failed"][-5:][::-1]
    running = [j for j in last.values() if j["type"] == "job.started"]
    unanalyzed = _rows("SELECT r.id, r.author, r.platform FROM refs r WHERE r.platform IN ('tiktok','youtube','instagram') "
                       "AND NOT EXISTS (SELECT 1 FROM shots s WHERE s.ref = r.id)")
    st = index.stats()
    return {
        "videos": _rows(_VIDEOS_SQL + " ORDER BY changed DESC LIMIT 8"),
        "pending_rules": index.rules("proposed"),
        "failed": [{"id": j["id"], "step": j["data"].get("step"), "time": j["time"], "error": str(j["data"].get("error", ""))[-300:]}
                   for j in failed],
        "running": [{"step": j["data"].get("step"), "time": j["time"]} for j in running],
        "waiting": queue.waiting(),
        "unanalyzed": unanalyzed,
        "base": {k: st[k] for k in ("styles", "patterns", "rules", "feedback", "refs", "events")},
    }


@app.get("/api/videos")
def videos() -> list[dict[str, Any]]:
    """Ролики по проектам (проекты без роликов — в конце, одной группой)."""
    _fresh()
    vids = _rows(_VIDEOS_SQL + " ORDER BY changed DESC")
    out = []
    for p in _rows("SELECT * FROM projects ORDER BY name"):
        p["style"] = _plain(p["style"])
        p["videos"] = [v for v in vids if v["project"] == p["id"]]
        out.append(p)
    return sorted(out, key=lambda p: (not p["videos"], -(len(p["videos"]))))


def _styles_rows() -> list[dict[str, Any]]:
    """Стили с числом рефов и паттернов, движком Студии и до 6 кадров."""
    rows = _rows("SELECT s.*, (SELECT count(*) FROM style_refs r WHERE r.style = s.id) AS refs, "
                 "(SELECT count(*) FROM style_patterns p WHERE p.style = s.id) AS patterns FROM styles s ORDER BY s.name")
    for st in rows:
        st["params"] = json.loads(st["params"] or "{}")
        st["engine"] = ENG.engine_of(st["engine"])
        if "/" in (st["author"] or ""):  # источник записан папкой — показываем имя папки, не путь (rules/studio-ui.md п. 4)
            st["author"] = f"папка «{st['author'].rstrip('/').split('/')[-1]}»"
        st["frames"] = _keyframes([r["ref"] for r in _rows("SELECT ref FROM style_refs WHERE style = ?", st["id"])], 6)
    return rows


def _style_videos(name: str) -> list[dict[str, Any]]:
    """Ролики проектов, у которых в паспорте указан этот стиль («как Ната» в поле «стиль/формат» проекта)."""
    key = name.split(" (")[0].lower()
    projects = [p["id"] for p in _rows("SELECT id, style FROM projects") if key in _plain(p["style"]).lower()]
    return [v for v in _rows(_VIDEOS_SQL + " ORDER BY changed DESC") if v["project"] in projects]


def _engine_card(e: dict[str, Any], styles: list[dict[str, Any]]) -> dict[str, Any]:
    mine = [s for s in styles if s["engine"] == e["id"]]
    vids = _rows("SELECT count(*) AS n FROM videos WHERE project IN (%s)" % ",".join("?" * len(e["projects"])),  # noqa: S608
                 *e["projects"])[0]["n"] if e["projects"] else 0
    frames = [f for s in sorted(mine, key=lambda s: -len(s["frames"])) for f in s["frames"]][:6]
    return {**{k: v for k, v in e.items() if k != "absorbs"}, "styles": len(mine), "videos": vids, "frames": frames}


@app.get("/api/styles")
def styles_list() -> list[dict[str, Any]]:
    """Короткий список стилей (для выбора стиля при скачивании рефа)."""
    _fresh()
    return [{"id": s["id"], "name": s["name"], "engine": s["engine"]} for s in _styles_rows()]


@app.get("/api/engines")
def engines() -> list[dict[str, Any]]:
    """Студия: карточки движков (движок = технология картинки) с числом стилей и роликов и кадрами лучших стилей."""
    _fresh()
    styles = _styles_rows()
    return [_engine_card(e, styles) for e in ENG.ENGINES]


@app.get("/api/engines/{engine_id}")
def engine(engine_id: str) -> dict[str, Any]:
    """Движок: описание, карточки его стилей (с кадрами — первыми), проекты на движке."""
    _fresh()
    e = ENG.get(engine_id)
    if not e:
        raise HTTPException(404, f"нет движка {engine_id}")
    styles = _styles_rows()
    mine = [s for s in styles if s["engine"] == engine_id]
    for s in mine:
        s["videos"] = len(_style_videos(s["name"]))
    mine.sort(key=lambda s: (-len(s["frames"]), -s["videos"], s["name"]))
    projects = _rows("SELECT p.id, p.name, (SELECT count(*) FROM videos v WHERE v.project = p.id) AS videos FROM projects p "
                     "WHERE p.id IN (%s) ORDER BY videos DESC, p.name" % ",".join("?" * len(e["projects"])), *e["projects"])  # noqa: S608
    return {"engine": _engine_card(e, styles), "styles": mine, "projects": projects}


def _recipe(name: str) -> list[dict[str, str]]:
    """Рецепт стиля из карточки в knowledge/styles/README.md: строки «- **Поле:** текст» под заголовком «### <стиль>»."""
    import re
    text = (KNOWLEDGE / "styles" / "README.md").read_text()
    cards = re.split(r"^### ", text, flags=re.M)[1:]
    key = name.split(" (")[0].lower()
    first = key.split()[0]
    card = next((c for c in cards if c.lower().startswith(key)), None) or next(
        (c for c in cards if c.lower().split()[0] == first and first not in ("как", "ультра")), None)
    if not card:
        return []
    hidden = {"Источник", "Референс"}  # пути к файлам — не для глаз пользователя (rules/studio-ui.md п. 4); рефы — своя вкладка
    return [{"label": m.group(1), "text": _plain(m.group(2))}
            for m in re.finditer(r"^- \*\*([^*]+?):\*\*\s*(.+)$", card.split("\n## ")[0], flags=re.M) if m.group(1) not in hidden]


@app.get("/api/styles/{style_id}")
def style(style_id: str) -> dict[str, Any]:
    """Стиль: рецепт, цифры разбора рефов, рефы с плёнкой, паттерны, правила, ролики в этом стиле."""
    _fresh()
    st = next((s for s in _styles_rows() if s["id"] == style_id), None)
    if not st:
        raise HTTPException(404, f"нет стиля {style_id}")
    refs = _rows("SELECT r.*, (SELECT count(*) FROM shots s WHERE s.ref = r.id) AS shots "
                 "FROM refs r JOIN style_refs s ON s.ref = r.id WHERE s.style = ? ORDER BY shots DESC", style_id)
    for r in refs:
        r["frames"] = _keyframes([r["id"]], 40)
    moods = [e["data"] for r in refs for e in E.find("analysis.done", r["id"]) if e["data"].get("kind") == "moodboard"]
    motion = _rows("SELECT json_extract(motion, '$.class') AS c, count(*) AS n FROM shots WHERE ref IN (%s) AND motion IS NOT NULL "
                   "GROUP BY c ORDER BY n DESC" % ",".join("?" * len(refs)), *[r["id"] for r in refs]) if refs else []  # noqa: S608
    numbers = {"refs_analyzed": len(moods), "shots": sum(m.get("shots") or 0 for m in moods),
               "avg_shot": round(sum(m["avg_shot"] for m in moods if m.get("avg_shot")) / len(moods), 2) if moods else None,
               "camera": {m["c"]: m["n"] for m in motion}}
    eng = ENG.get(st["engine"]) if st["engine"] else None
    return {"style": st, "engine": {"id": eng["id"], "name": eng["name"]} if eng else None,
            "recipe": _recipe(st["name"]), "numbers": numbers, "refs": refs,
            "patterns": _rows("SELECT p.*, sp.role FROM patterns p JOIN style_patterns sp ON sp.pattern = p.id WHERE sp.style = ?",
                              style_id),
            "rules": _rows("SELECT * FROM rules WHERE scope = ?", style_id),
            "videos": _style_videos(st["name"])}


@app.get("/api/projects")
def projects() -> list[dict[str, Any]]:
    _fresh()
    rows = _rows("SELECT p.*, (SELECT count(*) FROM videos v WHERE v.project = p.id) AS videos FROM projects p ORDER BY p.name")
    return rows


@app.get("/api/projects/{project_id}")
def project(project_id: str) -> dict[str, Any]:
    _fresh()
    found = _rows("SELECT * FROM projects WHERE id = ?", project_id)
    if not found:
        raise HTTPException(404, f"нет проекта {project_id}")
    vids = _rows("SELECT * FROM videos WHERE project = ? ORDER BY id", project_id)
    for v in vids:
        v["feedback"] = _rows("SELECT quote, time FROM feedback WHERE subject = ? ORDER BY time", v["id"])
    found[0]["style"] = _plain(found[0]["style"])
    return {"project": found[0], "videos": vids,
            "decisions": _rows("SELECT data, time FROM events WHERE subject = ? AND type = 'decision.recorded' "
                               "AND superseded_by IS NULL ORDER BY time", project_id)}


@app.get("/api/search")
def search(q: str, mode: str = "words", limit: int = 20) -> list[dict[str, Any]]:
    if mode == "meaning":
        from . import embed
        embed.update()
        return embed.search_text(q, limit)
    _fresh()
    return index.search(q, limit=limit)


@app.get("/api/rules")
def rules(status: str | None = None) -> list[dict[str, Any]]:
    _fresh()
    return index.rules(status)


class Decision(BaseModel):
    decision: str  # approve | reject
    reason: str = ""


@app.post("/api/rules/{rule_id}")
def decide(rule_id: str, body: Decision) -> dict[str, Any]:
    _fresh()
    found = [r for r in index.rules() if r["id"] == rule_id]
    if not found:
        raise HTTPException(404, f"нет правила {rule_id}")
    if body.decision not in ("approve", "reject"):
        raise HTTPException(400, "decision: approve или reject")
    if body.decision == "reject" and not body.reason.strip():
        raise HTTPException(400, "для отклонения нужна причина")
    data = {"rule": rule_id} if body.decision == "approve" else {"rule": rule_id, "reason": body.reason}
    try:
        ev = E.emit(f"rule.{'approved' if body.decision == 'approve' else 'rejected'}", rule_id, data, actor="user",
                    refs=[found[0]["proposed"]], source="Студия")
    except E.EventError as e:
        raise HTTPException(409, str(e)) from e
    _fresh()
    return {"event": ev["id"]}


@app.get("/api/steps")
def steps() -> dict[str, Any]:
    from . import pipeline
    return {n: {"group": s.group, "help": s.help, "paid": s.paid} for n, s in pipeline.STEPS.items()}


class JobIn(BaseModel):
    step: str
    args: list[str] = []


def _queue(step: str, args: list[str]) -> dict[str, Any]:
    from . import pipeline
    from . import queue
    try:
        return {"task": queue.add(step, args)}
    except pipeline.StepError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/jobs")
def add_job(body: JobIn) -> dict[str, Any]:
    return _queue(body.step, body.args)  # платные шаги так не ставятся (нужно «да»): у трат свои кнопки, например /api/fetch


@app.get("/api/inbox")
def inbox() -> dict[str, Any]:
    """Папки с телефона (только имена и размеры: облачные файлы не читаем — чтение зависает), скачанные рефы, разборы исходников."""
    _fresh()
    folders = []
    if INCOMING.is_dir():
        for d in (x for x in INCOMING.iterdir() if x.is_dir()):
            vids = [f for f in d.iterdir() if f.suffix.lower() in VIDEO_EXT]
            folders.append({"name": d.name, "path": str(d), "videos": len(vids), "in_cloud": sum(map(in_cloud, vids)),
                            "changed": mtime_iso(d)})
    folders.sort(key=lambda f: f["changed"], reverse=True)
    # скачанное по ссылке = рефы, заведённые командой fetch (одна строка на реф, даже если его потом исправляли)
    fetched = _rows("SELECT r.*, MIN(e.time) AS time, (SELECT keyframe FROM shots s WHERE s.ref = r.id ORDER BY n LIMIT 1) AS keyframe "
                    "FROM refs r JOIN events e ON e.subject = r.id AND e.type = 'reference.added' "
                    "WHERE e.actor = 'script:factory fetch' GROUP BY r.id ORDER BY time DESC LIMIT 12")
    return {"incoming": str(INCOMING), "folders": folders, "fetched": fetched,
            "footage": E.find("footage.analyzed")[-6:][::-1]}


class FetchIn(BaseModel):
    url: str
    style: str | None = None
    analyze: bool = True
    approve_spend: bool = False  # «да» на трату — отдельной кнопкой на странице


@app.post("/api/fetch")
def fetch_job(body: FetchIn) -> Any:
    from . import fetch as F
    url = body.url.strip()
    if not url.startswith(("https://", "http://")):
        raise HTTPException(400, "нужна ссылка вида https://…")
    paid = isinstance(F.provider(url, None, False), F.ApifyInstagram)
    if paid and not body.approve_spend:  # 402: Студия показывает кнопку подтверждения, в очередь ничего не ушло
        return JSONResponse({"spend": "Instagram скачивается через Apify: около $0,005 за ролик."}, status_code=402)
    args = [url, *(["--style", body.style] if body.style else []), *(["--analyze"] if body.analyze else []),
            *(["--approve-spend"] if paid else [])]
    return _queue("fetch", args)


class FootageIn(BaseModel):
    folder: str
    project: str


@app.post("/api/footage")
def footage_job(body: FootageIn) -> dict[str, Any]:
    src = (INCOMING / body.folder).resolve()
    if src.parent != INCOMING.resolve() or not src.is_dir():
        raise HTTPException(404, f"нет папки {body.folder} во входящих")
    return _queue("footage", [str(src), "--project", body.project.removeprefix("project:")])


@app.get("/api/media")
def media() -> dict[str, Any]:
    """Медиатека: вставки по категориям (каталог data/library.json), шрифты library/fonts, рефы из Базы."""
    _fresh()
    cat = json.loads((ENGINE / "data" / "library.json").read_text())["items"]
    inserts: dict[str, list[dict[str, Any]]] = {}
    for it in cat:
        inserts.setdefault(it["category"], []).append(
            {**it, "url": f"/files/inserts/{Path(it['file']).relative_to('assets/library')}"})
    # один шрифт лежит в нескольких форматах и копиях « 2» — показываем по одному, в лучшем формате
    best: dict[str, Path] = {}
    for f in sorted(FONTS.rglob("*"), key=lambda f: FONT_EXT.index(f.suffix.lower()) if f.suffix.lower() in FONT_EXT else 9):
        if f.suffix.lower() in FONT_EXT:
            best.setdefault(f.stem.removesuffix(" 2").lower(), f)
    fonts = sorted(best.values(), key=lambda f: f.name.lower())
    refs = _rows("SELECT r.*, (SELECT count(*) FROM shots s WHERE s.ref = r.id) AS shots FROM refs r ORDER BY r.author")
    for r in refs:
        r["frames"] = _keyframes([r["id"]], 6)
    return {"inserts": [{"category": k, "items": v} for k, v in sorted(inserts.items())],
            "fonts": [{"name": f.stem.removesuffix(" 2"), "family": f"f{i}", "url": f"/files/fonts/{f.relative_to(FONTS)}"} for i, f in enumerate(fonts)],
            "refs": refs, "persona": sum(1 for _ in (LIBRARY / "persona").rglob("*") if _.is_file() and _.name != ".DS_Store")}


@app.get("/api/jobs")
def jobs() -> dict[str, Any]:
    from . import queue
    return {"waiting": queue.waiting(), "recent": E.find(("job.started", "job.finished", "job.failed"))[-30:][::-1]}


def _served(root: Path, path: str) -> FileResponse:
    target = (root / path).resolve()
    if not target.is_relative_to(root.resolve()) or not target.is_file():
        raise HTTPException(404)
    return FileResponse(target)


@app.get("/base/images/{path:path}")
def base_file(path: str) -> FileResponse:
    """Картинки Базы (кадры, листы, палитры) — только из base/images."""
    return _served(SERVED["base"], path)


@app.get("/files/{area}/{path:path}")
def area_file(area: str, path: str) -> FileResponse:
    """Вставки и шрифты для Медиатеки — только из своих папок."""
    if area not in SERVED or area == "base":
        raise HTTPException(404)
    return _served(SERVED[area], path)


if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{full:path}")
    def spa(full: str) -> FileResponse:
        """Любой адрес страницы отдаёт интерфейс (маршруты внутри React). index.html не кэшируется — иначе после сборки
        браузер показывает прежнюю версию; файлы сборки с хешем в имени кэшировать можно."""
        return FileResponse(DIST / "index.html", headers={"Cache-Control": "no-cache"})


def serve(port: int = 8765) -> None:
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")

