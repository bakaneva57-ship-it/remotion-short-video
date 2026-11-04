"""API Студии (FastAPI): чтение Базы, решения по правилам, очередь и шаги конвейера; отдаёт собранный интерфейс engine/studio/dist.

Запуск: `tools/factory studio` → http://127.0.0.1:8765 . Только локально (Mac); переезд на сервер — роадмап Д6.
Архитектура: knowledge/architecture/studio-v0.2.md. Писать в Базу — только через events (как и команды).
"""
from __future__ import annotations

import json
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import events as E
from . import index
from .paths import BASE, ENGINE

DIST = ENGINE.parent / "studio" / "dist"
ENGINES = {"engine:real": "Монтаж реальных видео", "engine:motion": "Моушен", "engine:mult": "Мультики",
           "engine:3d": "3D", "engine:html": "HTML-моушен"}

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


@app.get("/api/engines")
def engines() -> list[dict[str, Any]]:
    _fresh()
    styles = _rows("SELECT s.*, (SELECT count(*) FROM style_refs r WHERE r.style = s.id) AS refs, "
                   "(SELECT count(*) FROM style_patterns p WHERE p.style = s.id) AS patterns, "
                   "(SELECT count(*) FROM projects pr WHERE pr.style = s.name) AS projects FROM styles s ORDER BY s.name")
    out = []
    for eid, title in ENGINES.items():
        group = [s for s in styles if s["engine"] == eid]
        for s in group:
            s["params"] = json.loads(s["params"] or "{}")
            refs = [r["ref"] for r in _rows("SELECT ref FROM style_refs WHERE style = ?", s["id"])]
            s["frames"] = _keyframes(refs, 6)
        out.append({"id": eid, "title": title, "styles": group})
    return out


@app.get("/api/styles/{style_id}")
def style(style_id: str) -> dict[str, Any]:
    _fresh()
    found = _rows("SELECT * FROM styles WHERE id = ?", style_id)
    if not found:
        raise HTTPException(404, f"нет стиля {style_id}")
    st = found[0]
    st["params"] = json.loads(st["params"] or "{}")
    refs = _rows("SELECT r.* FROM refs r JOIN style_refs s ON s.ref = r.id WHERE s.style = ?", style_id)
    for r in refs:
        r["frames"] = _keyframes([r["id"]], 24)
    return {"style": st, "refs": refs,
            "patterns": _rows("SELECT p.*, sp.role FROM patterns p JOIN style_patterns sp ON sp.pattern = p.id WHERE sp.style = ?",
                              style_id),
            "rules": _rows("SELECT * FROM rules WHERE scope = ?", style_id)}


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


@app.post("/api/jobs")
def add_job(body: JobIn) -> dict[str, Any]:
    from . import pipeline
    from . import queue
    try:
        return {"task": queue.add(body.step, body.args)}  # платные шаги из Студии — пока только через терминал с «да»
    except pipeline.StepError as e:
        raise HTTPException(400, str(e)) from e


@app.get("/api/jobs")
def jobs() -> dict[str, Any]:
    from . import queue
    return {"waiting": queue.waiting(), "recent": E.find(("job.started", "job.finished", "job.failed"))[-30:][::-1]}


@app.get("/base/{path:path}")
def base_file(path: str) -> FileResponse:
    """Картинки Базы (кадры, листы, палитры) — только из base/images."""
    target = (BASE / path).resolve()
    if not str(target).startswith(str((BASE / "images").resolve())) or not target.is_file():
        raise HTTPException(404)
    return FileResponse(target)


if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{full:path}")
    def spa(full: str) -> FileResponse:
        """Любой адрес страницы отдаёт интерфейс (маршруты внутри React)."""
        return FileResponse(DIST / "index.html")


def serve(port: int = 8765) -> None:
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")

