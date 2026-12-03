"""API Студии (FastAPI): чтение Базы, решения по правилам, очередь и шаги конвейера, Входящие (скачать по ссылке, папки
с телефона), Медиатека (вставки, шрифты, рефы); отдаёт собранный интерфейс engine/studio/dist.

Запуск: `tools/factory studio` → http://127.0.0.1:8765 . Только локально (Mac); переезд на сервер — роадмап Д6.
Архитектура: knowledge/architecture/studio-v0.2.md. Писать в Базу — только через events (как и команды).
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import subprocess
import time
import threading
from functools import lru_cache
from secrets import token_hex
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Literal

from anyio import CapacityLimiter, to_thread
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from .storage import append_line, atomic_bytes, atomic_text, file_lock, replacement, serialized

from . import events as E
from . import index
from . import engines as ENG
from urllib.parse import quote
from . import work as W
from . import notes as N
from .paths import BASE, CACHE, ENGINE, EXCHANGE, FACTORY, KNOWLEDGE, LIBRARY, PROJECTS, RENDERS
from .util import VIDEO_EXT, copy_image, in_cloud, mtime_iso, slug

DIST = ENGINE.parent / "studio" / "dist"
INCOMING = EXCHANGE / "входящие"  # клипы с телефона (iCloud «Монтаж-обмен»)
INSERTS = ENGINE / "public" / "assets" / "library"  # библиотека вставок, каталог data/library.json
FONTS = LIBRARY / "fonts"
FONT_EXT = [".otf", ".ttf", ".woff2", ".woff"]  # порядок = какой формат брать, если есть несколько
# адреса файлов, которые Студия может показать: только эти папки (всё остальное — 404)
SERVED = {"base": BASE / "images", "inserts": INSERTS, "fonts": FONTS, "renders": RENDERS, "public": ENGINE / "public", "refs": LIBRARY / "refs"}

VK_GROUP = PROJECTS / "vk-group"

app = FastAPI(title="Студия контент-завода")


@app.exception_handler(json.JSONDecodeError)
async def invalid_stored_json(request: Request, error: json.JSONDecodeError) -> JSONResponse:
    return JSONResponse({"detail": "Файл данных временно недоступен или повреждён"}, status_code=503)


def _rows(sql: str, *args: Any) -> list[dict[str, Any]]:
    with index.connect() as c:
        return [dict(r) for r in c.execute(sql, args)]


_INDEX_REFRESH = threading.Lock()
_MEDIA_LIMITER = CapacityLimiter(4)
_FAST_LIMITER = CapacityLimiter(8)  # 24.11: «Мне» и счётчик — не конкурируют с тяжёлыми carousel/desk операциями


def _fresh() -> None:
    """Пересобрать индекс, если журнал менялся (команды в терминале пишут в Базу параллельно со Студией)."""
    with _INDEX_REFRESH:
        sig = E.journal().signature()
        if getattr(_fresh, "sig", None) != sig:
            index.rebuild()
            _fresh.sig = sig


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


def _video_extra(v: dict[str, Any]) -> dict[str, Any]:
    """Обложка (кадр 1,5 с из последнего файла, кэш в base/images/covers), «о чём» (первые слова речи из SCORE.md), статус (PASSPORT)."""
    import re
    import subprocess
    from .paths import PROJECTS
    folder = PROJECTS / v["id"].removeprefix("video:").replace("/", "/videos/", 1)
    about, status = "", ""
    score = folder / "SCORE.md"
    if score.exists():
        speech = [c[2].strip() for c in (ln.split("|") for ln in score.read_text().splitlines() if re.match(r"^\| \d+:\d", ln)) if len(c) > 2 and c[2].strip()]
        about = " ".join(x.replace(" / ", " ") for x in speech[:4])[:160]
    passport = folder / "PASSPORT.md"
    editorial_file = folder / "editorial.json"
    editorial = json.loads(editorial_file.read_text()) if editorial_file.is_file() else {}
    if passport.exists():
        m = re.search(r"^\| Статус \| (.+?) \|", passport.read_text(), flags=re.M)
        status = _plain(m.group(1)) if m else ""
    cover = None
    files = [Path(e["data"]["path"]) for e in E.find("video.version_rendered", v["id"]) if e["data"].get("path")]
    src = next((f for f in reversed(files) if f.exists()), None)
    if src:
        # Новая версия ролика должна получать собственную обложку, включая URL для кэша браузера.
        dst = BASE / "images" / "covers" / f"{slug(v['id'].removeprefix('video:'), 80)}-{src.stat().st_mtime_ns}.jpg"
        dst.parent.mkdir(parents=True, exist_ok=True)
        with file_lock(dst):
            if not dst.exists():
                try:
                    with replacement(dst) as tmp:
                        subprocess.run(["ffmpeg", "-v", "error", "-ss", "1.5", "-i", str(src), "-frames:v", "1",
                                        "-vf", "scale=320:-2", "-y", str(tmp)], capture_output=True, timeout=15, check=True)
                        if not tmp.stat().st_size:
                            raise OSError("пустая обложка")
                except (OSError, subprocess.SubprocessError):
                    pass
        cover = f"images/covers/{dst.name}" if dst.exists() else None
    decisions = E.find("decision.recorded", v["id"])
    font = next((e["data"] for e in reversed(decisions) if e["data"].get("kind") == "font"), None)
    mark = next((e["data"]["mark"] for e in reversed(decisions) if e["data"].get("kind") == "mark"), None)
    file = next((f"/files/renders/{f.relative_to(RENDERS)}" for f in reversed(files) if f.is_absolute() and f.is_relative_to(RENDERS) and f.exists()), None)
    # чистовой для выкладки (ловушка 11.11): «Скачать» отдаёт только его, черновик не скачивается
    # 24.11 (её вопрос): старый чистовик не показывать, если после него собран новый черновик — иначе «Скачать» до оценки отдаёт прошлую версию
    final = None
    for e in reversed(E.find("video.version_rendered", v["id"])):
        if e["data"].get("kind") != "final":
            break
        if Path(e["data"]["path"]).is_file() and Path(e["data"]["path"]).is_relative_to(RENDERS):
            final = f"/files/renders/{Path(e['data']['path']).relative_to(RENDERS)}"; break
    st = next((e["data"]["style"] for e in reversed(decisions) if e["data"].get("kind") == "style"), None)
    style = next(({"id": r["id"], "name": r["name"]} for r in _rows("SELECT id, name FROM styles WHERE id = ?", st)), None) if st else None
    hid = next((e["data"]["hidden"] for e in reversed(decisions) if e["data"].get("kind") == "hidden"), None)
    # убран из списков: она нажала «Убрать», либо поставила «не берём» и не вернула (решение 11.11: «удаляем» должно срабатывать)
    v = {**v, "hidden": hid if hid is not None else mark in ("drop", "meh")}  # 17.11: «стрёмно» тоже уходит вниз, но в свой список
    return {**v, "title": editorial.get("title") or v["title"], "format": editorial.get("format"), "reference": editorial.get("reference"),
            "review_status": editorial.get("review_status"), "review_note": editorial.get("review_note"),
            "about": about, "status": status, "cover": cover, "judges": _judges(v["id"]), "questions": _questions(v["id"]),
            "font": font["font"] if font else None, "mark": mark, "file": file, "final": final, "work": W.status(v["id"]), "unsent": _unsent(v["id"]),
            "open_notes": _open_notes(v["id"]), "style": style}


def _open_notes(video_id: str) -> int:
    """Сколько её правок по ролику ещё не погашено. Есть такие — ролик «на правках», даже если раньше стояло «нормальный» (11.11 вечер)."""
    from . import notes as N
    return sum(1 for n in N.pending() if N._order_subject(n["subject"]) == video_id)


def _unsent(video_id: str) -> list[str]:
    """Правки и ответы пользователя после последнего заказа — их заберёт следующее «Отдать в работу»."""
    last = max((e["time"] for e in E.find("work.requested", video_id)), default="")
    return [e["id"] for e in E.find(("feedback.said", "question.answered", "decision.recorded"), video_id)
            if e["actor"] == "user" and e["time"] > last and e["data"].get("kind") not in ("mark", "hidden")]  # отметка и «убрать» — не правки


def _judges(video_id: str) -> dict[str, Any] | None:
    """Последняя оценка судей (critic-v0.1): Проверяющий (код), Критик-вкус (агент), итог и вердикт, провалы словами."""
    ev = next((e for e in reversed(E.find("analysis.done", video_id)) if e["data"].get("kind") == "critic"), None)
    return {k: ev["data"].get(k) for k in ("version", "checker", "taste", "total", "verdict", "rounds", "notes")} if ev else None


def _reply_work(ids: set[str]) -> dict[str, dict[str, Any]]:
    """Только заказ, содержащий ID этого ответа, подтверждает исполнителя."""
    owners = {}
    for order in W.requests() if ids else []:
        if not order["updates"]:
            continue
        update = order["updates"][-1]
        for item in ids.intersection(order["event"]["data"].get("items", [])):
            owners[item] = {"state": update["data"]["stage"], "owner": N.who(update["actor"])}
    resolutions = N._resolutions() if ids else {}
    for item in ids.intersection(resolutions):
        resolution = resolutions[item]
        owners[item] = {"state": resolution["data"]["status"], "owner": N.who(resolution["actor"])}
    return owners


def _questions(video_id: str | None = None) -> list[dict[str, Any]]:
    """Вопросы и ответы из Базы, с исполнителем по связанному заказу."""
    answers = {e["data"]["question"]: e for e in E.find("question.answered", video_id)}
    owners = _reply_work({e["id"] for e in answers.values()})
    out = []
    for q in E.find("question.asked", video_id):
        data = q["data"]
        answer = answers.get(q["id"])
        out.append({
            "id": q["id"], "subject": q["subject"], "text": data["text"], "time": q["time"],
            "at": data.get("at"), "to": data.get("to"), "kind": data.get("kind", "text"),
            "choices": data.get("choices", []),
            "options": [{**o, "url": _public_url(o.get("src", ""))} for o in data.get("options", [])],
            "answer": answer["data"]["text"] if answer else None,
            "pick": answer["data"].get("pick") if answer else None,
            "reply_status": owners.get(answer["id"]) if answer else None,
        })
    return out


def _public_url(src: str) -> str | None:
    """Файл варианта вставки (путь от engine/remotion/public) → адрес для Студии."""
    return f"/files/public/{src}" if src and (ENGINE / "public" / src).is_file() else None


@app.get("/api/build")
def build_id() -> dict[str, str]:
    """Какая сборка интерфейса сейчас лежит в dist: открытая вкладка сравнивает со своей и предлагает обновиться."""
    import re
    html = (DIST / "index.html").read_text() if (DIST / "index.html").exists() else ""
    m = re.search(r"/assets/(index-[\w-]+\.js)", html)
    return {"build": m.group(1) if m else ""}


@app.get("/api/desk")
async def desk_route() -> dict[str, Any]:
    return await to_thread.run_sync(desk, limiter=_MEDIA_LIMITER)


def desk() -> dict[str, Any]:
    """Стол: ролики в работе, что ждёт решения пользователя, что делает завод — без служебных подробностей."""
    from . import queue
    _fresh()
    jobs = E.find(("job.started", "job.finished", "job.failed"))
    last: dict[str, dict] = {}
    for j in jobs:  # последнее состояние каждой задачи
        last[j["subject"]] = j
    now = datetime.now().astimezone()
    age_h = lambda j: (now - datetime.fromisoformat(j["time"])).total_seconds() / 3600  # noqa: E731
    failed = [j for j in last.values() if j["type"] == "job.failed" and age_h(j) < 48][-5:][::-1]
    running = [j for j in last.values() if j["type"] == "job.started" and age_h(j) < 6]  # старше — оборвалась, не «идёт»
    unanalyzed = _rows("SELECT r.id, r.author, r.platform FROM refs r WHERE r.platform IN ('tiktok','youtube','instagram') "
                       "AND NOT EXISTS (SELECT 1 FROM shots s WHERE s.ref = r.id)")
    st = index.stats()
    return {
        "videos": [v for v in (_video_extra(r) for r in _rows(_VIDEOS_SQL + " ORDER BY changed DESC LIMIT 30"))
                   if not v["hidden"] and v["file"]][:8],
        "pending_rules": index.rules("proposed"),
        "failed": [{"id": j["id"], "step": j["data"].get("step"), "time": j["time"], "error": str(j["data"].get("error", ""))[-300:]}
                   for j in failed],
        "running": [{"step": j["data"].get("step"), "time": j["time"]} for j in running],
        "waiting": queue.waiting(),
        "unanalyzed": unanalyzed,
        "base": {k: st[k] for k in ("styles", "patterns", "rules", "feedback", "refs", "events")},
    }


@app.get("/api/ready")
def ready_videos() -> list[dict[str, Any]]:
    """«Готово к выкладке» (решение 7.11 вечер: скачивать ролики из Студии, а не искать по папкам): ролики, у которых в PASSPORT.md
    статус «одобрен»; файл — версия, названная в статусе («черновик N»), иначе последняя. Ссылка — /api/download (файл как есть)."""
    import re
    from .paths import PROJECTS
    _fresh()
    out = []
    for passport in sorted(PROJECTS.glob("*/videos/*/PASSPORT.md")):
        m = re.search(r"\|\s*Статус\s*\|([^|]*)\|", passport.read_text())
        vid = f"video:{passport.parents[2].name}/{passport.parent.name}"
        dec = [e["data"] for e in E.find("decision.recorded", vid) if e["data"].get("kind") == "mark"]
        mark_ok = bool(dec) and dec[-1].get("mark") in ("best", "good", "ok")  # её отметка «лучший/хороший/нормальный» (11.11)
        approved = bool(m) and "одобрен" in m.group(1).lower() and "не одобрен" not in m.group(1).lower()
        if not (mark_ok or approved):
            continue
        # выдаём только чистовой (ловушка 11.11 «выдаётся черновик»): нет чистового — ролика в списке нет
        finals = [v for v in (e["data"] for e in E.find("video.version_rendered", vid)) if v.get("kind") == "final" and Path(v["path"]).expanduser().is_file()]
        if not finals:
            continue
        pick = finals[-1]
        path = Path(pick["path"]).expanduser()
        if not (path.is_file() and path.is_relative_to(RENDERS)):
            continue
        out.append({"id": vid, "title": passport.parent.name, "version": pick["version"], "status": m.group(1).strip().replace("*", "") if m else "",
                    "size_mb": round(path.stat().st_size / 1e6, 1), "url": f"/api/download/{path.relative_to(RENDERS)}"})
    return out


@app.get("/api/insta")
def insta_reels() -> dict[str, Any]:
    """Охваты своих рилсов Instagram (16.11): последний сбор по каждому ролику из Базы (analysis.done kind insights)."""
    last: dict[str, dict[str, Any]] = {}
    for ev in E.find("analysis.done"):
        if ev["data"].get("kind") == "insights" and ev["subject"].startswith("asset:instagram:"):
            last[ev["subject"]] = ev
    reels = [{"id": s.split(":")[-1], "permalink": e["data"].get("permalink"), "posted": e["data"].get("posted"),
              "caption": (e["data"].get("caption") or "")[:120], "pulled": e["time"], **(e["data"].get("metrics") or {})}
             for s, e in last.items()]
    return {"reels": sorted(reels, key=lambda r: r.get("posted") or "", reverse=True)}


@app.post("/api/insta/pull")
def insta_pull() -> dict[str, Any]:
    """Забрать свежие цифры из Instagram в Базу (официальный API, только чтение)."""
    from . import insta as I
    try:
        return {"reels": len(I.pull(30))}
    except I.InstaError as e:
        raise HTTPException(502, str(e)) from None


from .carousel_edit import router as _carousel_edit_router, edits as _carousel_edits
app.include_router(_carousel_edit_router)


# ---- Карусели (17.11): projects/*/carousels/<NN-имя>/png/*.png ----
def _carousel_dirs() -> list[Path]:
    from .paths import PROJECTS
    return sorted(PROJECTS.glob("*/carousels/*/png"))


def _carousel_versions(d: Path) -> list[dict[str, Any]]:
    """Прошлые версии карусели (её просьба 18.11: «покажи мне итерации этого поста до этого»): папки old*/png*, новые сверху."""
    out = []
    for png in [p for p in d.glob("old*/png*") if p.is_dir()]:
        files = sorted(f.name for f in png.glob("*.png"))
        if files:
            out.append({"dir": f"{png.parent.name}/{png.name}", "time": png.stat().st_mtime, "slides": files})
    return sorted(out, key=lambda v: -v["time"])


@app.get("/api/carousels/{project}/{name}/old/{vdir}/{vpng}/{fname}")
def carousel_old_file(project: str, name: str, vdir: str, vpng: str, fname: str) -> FileResponse:
    from .paths import PROJECTS
    base = (PROJECTS / project / "carousels" / name).resolve()
    f = (base / vdir / vpng / fname).resolve()
    if not vdir.startswith("old") or not f.is_relative_to(base) or not f.is_file() or f.suffix.lower() != ".png":
        raise HTTPException(404)
    return FileResponse(f, headers={"Cache-Control": "max-age=3600"})


@app.get("/api/carousels")
async def carousels_route() -> list[dict[str, Any]]:
    return await to_thread.run_sync(carousels, limiter=_MEDIA_LIMITER)


def carousels() -> list[dict[str, Any]]:
    from .paths import PROJECTS
    from . import notes as N, carousel_critic as C, carousel_stats as CS
    res = N._resolutions()
    said: dict[str, list] = {}
    for ev in E.find("feedback.said"):  # один проход по Базе вместо прохода на каждую карусель
        said.setdefault(ev["subject"], []).append(ev)
    questions: dict[str, list] = {}
    for q in _questions():
        questions.setdefault(q["subject"], []).append(q)
    out = []
    for png in _carousel_dirs():
        d = png.parent
        proj = d.parents[1].name
        slides = sorted(f.name for f in png.glob("*.png"))
        if not slides:
            continue
        title = d.name
        num = d.name.split("-")[0]
        pas = PROJECTS / proj / "videos" / f"carousel-{num}" / "PASSPORT.md"
        if pas.is_file():
            first = pas.read_text(encoding="utf-8").splitlines()[:1]
            if first:
                title = first[0].lstrip("# ").strip() or title
        cid = f"carousel:{proj}/{d.name}"
        source = C._read_object(d / 'source.json')
        origin = None
        if str(source.get('permalink', '')).startswith('https://www.instagram.com/reel/'):
            origin = {k: source.get(k) for k in ['permalink', 'views', 'measured', 'trial_status', 'selection']}

        review = C.status(d)
        out.append({"id": cid, "project": proj, "name": d.name, "title": title, "slides": slides, "review": review,
                    "editorial_decision": C.editorial_decision(d, review["revision"]), "origin": origin, "published": CS.read(d), "versions": _carousel_versions(d), "manual_edits": len(_carousel_edits(d)),
                    "questions": questions.get(cid, []) + questions.get(f"video:{proj}/carousel-{num}", []),
                    "notes": [{"id": e["id"], "text": e["data"]["quote"], "time": e["time"], **N.state(e, res)}
                              for e in reversed(said.get(f"video:{proj}/carousel-{num}", []))]})
    return out


@app.get("/api/carousels/{project}/{name}/png/{fname}")
def carousel_file(project: str, name: str, fname: str) -> FileResponse:
    from .paths import PROJECTS
    base = (PROJECTS / project / "carousels" / name / "png").resolve()
    f = (base / fname).resolve()
    if not f.is_relative_to(base) or not f.is_file() or f.suffix.lower() != ".png":
        raise HTTPException(404)
    # 21.11: смотреть можно всегда (замок Критика прятал фото у всех 27 — она не видела ничего); замок остаётся на скачивании и выкладке
    return FileResponse(f, headers={"Cache-Control": "no-cache"})


@app.get("/api/carousels/{project}/{name}/download")
async def carousel_download_route(project: str, name: str) -> Response:
    return await to_thread.run_sync(carousel_download, project, name, limiter=_MEDIA_LIMITER)


def carousel_download(project: str, name: str) -> Response:
    """Все актуальные PNG карусели одним ZIP, без пережатия и служебных файлов."""
    import io
    import zipfile
    from .paths import PROJECTS

    # Разрешаем только реально перечисленные карусели, а не произвольный путь.
    folder = next((p for p in _carousel_dirs() if p.parent.name == name and p.parents[2].name == project), None)
    if folder is None or not folder.resolve().is_relative_to(PROJECTS.resolve()):
        raise HTTPException(404, "нет такой карусели")
    from . import carousel_critic as C
    if not C.status(folder.parent)["allowed"]:
        raise HTTPException(409, "Карусель ещё проходит проверку. Скачивание появится после доработки.")
    files = sorted(p for p in folder.glob("*.png") if p.is_file() and p.resolve().is_relative_to(folder.resolve()))
    if not files:
        raise HTTPException(404, "у карусели пока нет слайдов")

    def signature() -> list[tuple[str, int, int]]:
        return [(p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in sorted(folder.glob("*.png")) if p.is_file()]

    before = signature()
    if [file.name for file in files] != [entry[0] for entry in before]:
        raise HTTPException(409, "Слайды сейчас обновляются. Повтори скачивание через несколько секунд.")
    archive = io.BytesIO()
    try:
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as output:
            for file in files:
                output.write(file, arcname=file.name)
        if signature() != before:
            raise HTTPException(409, "Слайды сейчас обновляются. Повтори скачивание через несколько секунд.")
    except FileNotFoundError as e:
        raise HTTPException(409, "Слайды сейчас обновляются. Повтори скачивание через несколько секунд.") from e
    filename = quote(f"{project}-{name}.zip", safe="")
    return Response(archive.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}", "Cache-Control": "no-store"})


class CarouselPublishIn(BaseModel):
    permalink: str = ""


@app.post("/api/carousels/{project}/{name}/publish")
def carousel_publish(project: str, name: str, body: CarouselPublishIn) -> dict[str, Any]:
    """Она выложила карусель: связать с постом dadaria_ai и сразу сделать первый замер (дальше — 1/3/7 день по службе)."""
    from . import carousel_stats as CS, insta
    folder = next((p.parent for p in _carousel_dirs() if p.parent.name == name and p.parents[2].name == project), None)
    if folder is None:
        raise HTTPException(404, "нет такой карусели")
    if "instagram.com/" not in body.permalink:
        raise HTTPException(400, "нужна ссылка на пост Instagram")
    try:
        CS.link(folder, body.permalink.strip())
        CS.measure(folder)
    except insta.InstaError as e:
        raise HTTPException(409, str(e)) from e
    return {"published": CS.read(folder)}


class CarouselNoteIn(BaseModel):
    text: str = ""


@app.post("/api/carousels/{project}/{name}/notes")
def carousel_note(project: str, name: str, body: CarouselNoteIn) -> dict[str, Any]:
    text = body.text.strip()
    if not text:
        raise HTTPException(400, "пустая правка")
    cid = f"carousel:{project}/{name}"
    if not any(f"carousel:{p.parents[2].name}/{p.parent.name}" == cid for p in _carousel_dirs()):
        raise HTTPException(404, "нет такой карусели")
    # 17.11: тип carousel.note не входил в схему Базы → правка не сохранялась; пишем обычной правкой к ролику-карусели
    vid = f"video:{project}/carousel-{name.split('-')[0]}"
    ev = E.emit("feedback.said", vid, {"quote": text, "kind": "note"}, actor="user", source="Студия: Карусели")
    return {"event": ev["id"]}


@app.get("/api/download/{path:path}")
def download(path: str) -> FileResponse:
    """Файл из папки «Ролики» с заголовком «скачать» (исходное качество, без пережатия)."""
    target = (RENDERS / path).resolve()
    if not target.is_relative_to(RENDERS.resolve()) or not target.is_file() or target.suffix.lower() not in VIDEO_EXT:
        raise HTTPException(404)
    return FileResponse(target, filename=target.name)


@app.get("/api/videos")
async def videos_route() -> list[dict[str, Any]]:
    return await to_thread.run_sync(videos, limiter=_MEDIA_LIMITER)


def videos() -> list[dict[str, Any]]:
    """Ролики по проектам (проекты без роликов — в конце, одной группой)."""
    _fresh()
    vids = [_video_extra(v) for v in _rows(_VIDEOS_SQL + " ORDER BY changed DESC")]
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


def _names(st: dict[str, Any]) -> list[str]:
    """Прежние названия стиля (после переименования в Студии) и нынешнее: по ним ищутся рецепт и ролики.
    Первым — самое старое: под ним стиль записан в документах."""
    return [*st["params"].get("aliases", []), st["name"]]


def _style_own() -> dict[str, str]:
    """Ролик → свой стиль: из video.created и переноса (decision.recorded kind style, 12.11)."""
    own = {e["subject"]: e["data"]["style"] for e in E.find("video.created") if e["data"].get("style")}
    return own | {e["subject"]: e["data"]["style"] for e in E.find("decision.recorded") if e["data"].get("kind") == "style" and e["data"].get("style")}


def _style_videos(st: dict[str, Any], own: dict[str, str] | None = None, rows: list[dict[str, Any]] | None = None, projs: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Ролики проектов этого стиля: проекты, явно привязанные к стилю в Базе (params.projects), и проекты, у которых в
    паспорте указан этот стиль («как Ната» в поле «стиль/формат» проекта)."""
    keys = {n.split(" (")[0].lower() for n in _names(st)}
    projects = set(st["params"].get("projects", [])) | {
        p["id"] for p in (projs if projs is not None else _rows("SELECT id, style FROM projects")) if any(k in _plain(p["style"]).lower() for k in keys)}
    # ролик со своим стилем (video.created data.style или перенос) — только у этого стиля, даже если проект «как Ната»
    own = own if own is not None else _style_own()
    return [v for v in (rows if rows is not None else _rows(_VIDEOS_SQL + " ORDER BY changed DESC"))
            if own.get(v["id"]) == st["id"] or (v["id"] not in own and v["project"] in projects)]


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
    out, own = [], _style_own()
    rows, projs = _rows(_VIDEOS_SQL + " ORDER BY changed DESC"), _rows("SELECT id, style FROM projects")
    for s in _styles_rows():
        vids = _style_videos(s, own, rows, projs)
        covers = (BASE / "images" / "covers" / f"{slug(x['id'].removeprefix('video:'), 80)}.jpg" for x in vids[:12])  # готовые обложки роликов, без пересчёта
        cover = s["params"].get("cover") or next((f"images/covers/{c.name}" for c in covers if c.exists()), None) \
            or (s["frames"][0]["keyframe"] if s["frames"] else None)
        out.append({"id": s["id"], "name": s["name"], "engine": s["engine"], "videos": len(vids), "cover": cover,
                    "format": s["params"].get("format", ""), "color": s["params"].get("color")})
    return out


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
        s["videos"] = len(_style_videos(s))
    mine.sort(key=lambda s: (-len(s["frames"]), -s["videos"], s["name"]))
    projects = _rows("SELECT p.id, p.name, (SELECT count(*) FROM videos v WHERE v.project = p.id) AS videos FROM projects p "
                     "WHERE p.id IN (%s) ORDER BY videos DESC, p.name" % ",".join("?" * len(e["projects"])), *e["projects"])  # noqa: S608
    return {"engine": _engine_card(e, styles), "styles": mine, "projects": projects}


def _recipe(name: str, author: str = "") -> list[dict[str, str]]:
    """Рецепт стиля из карточки в knowledge/styles/README.md: строки «- **Поле:** текст» под заголовком «### <стиль>».
    Карточка ищется по названию, а для стилей авторов — по нику (@tenfoldmarc), потому что названия теперь русские."""
    import re
    text = (KNOWLEDGE / "styles" / "README.md").read_text()
    cards = re.split(r"^### ", text, flags=re.M)[1:]
    key = name.split(" (")[0].lower()
    first = key.split()[0]
    handle = author.lower() if author.startswith("@") else "\0"
    card = next((c for c in cards if c.lower().startswith(key)), None) or next(
        (c for c in cards if handle in c.split("\n")[0].lower()), None) or next(
        (c for c in cards if c.lower().split()[0] == first and first not in ("как", "ультра")), None)
    if not card:
        return []
    hidden = {"Источник", "Референс"}  # пути к файлам — не для глаз пользователя (rules/studio-ui.md п. 4); рефы — своя вкладка
    return [{"label": m.group(1), "text": _plain(m.group(2))}
            for m in re.finditer(r"^- \*\*([^*]+?):\*\*\s*(.+)$", card.split("\n## ")[0], flags=re.M) if m.group(1) not in hidden]


def _doc_sections(rel_path: str) -> list[dict[str, str]]:
    """Документ стиля по разделам «## …» простым текстом (без разметки): таблица — строками «ячейка — ячейка»."""
    import re
    from .paths import FACTORY
    path = (FACTORY / rel_path).resolve()
    if not path.is_relative_to(FACTORY) or not path.is_file():
        return []
    out: list[dict[str, str]] = []
    for block in re.split(r"^## ", path.read_text(), flags=re.M)[1:]:
        title, _, body = block.partition("\n")
        lines = []
        for ln in body.splitlines():
            ln = ln.strip()
            if not ln or re.fullmatch(r"\|?[\s:|-]+\|?", ln) or ln.startswith("```"):
                continue
            if ln.startswith("|"):
                ln = " — ".join(c.strip() for c in ln.strip("|").split("|") if c.strip())
            lines.append(_plain(re.sub(r"^#+\s*|^>\s*", "", ln)))
        out.append({"title": _plain(title), "text": "\n".join(lines)[:6000]})
    return out


def _style_docs(style_id: str) -> list[dict[str, Any]]:
    """Документы, привязанные к стилю в Базе (research.recorded со ссылкой на стиль): разбор, плейбук, исследования, правила."""
    docs = []
    for e in E.find("research.recorded"):
        if style_id in (e.get("refs") or []):
            doc = e["data"]["doc"]
            docs.append({"doc": doc, "topic": e["data"].get("topic") or Path(doc).stem, "sections": _doc_sections(doc)})
    return docs


def _reading(ref: str) -> dict[str, Any] | None:
    """Лента читалки рефа для Студии: подписи, лица, удары, склейки (architecture/reader-v0.1.md). Текст интерфейсов не отдаём."""
    from .paths import FACTORY
    ev = next((e for e in E.find("analysis.done", ref) if e["data"]["kind"] == "reading"), None)
    path = FACTORY / ev["data"]["data_path"] if ev else None
    if not path or not path.exists():
        return None
    r = json.loads(path.read_text())
    cuts_file = path.parent / "cuts.txt"
    return {"duration": r["duration"], "numbers": r["numbers"], "beats": r["beats"], "faces": r["faces"],
            "captions": [{k: t[k] for k in ("from", "to", "s", "typing")} for t in r["text"] if t["kind"] == "caption"],
            "cuts": [float(x) for x in cuts_file.read_text().split()] if cuts_file.exists() else []}


def _avg_numbers(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Цифры стиля по всем прочитанным рефам: средние для чисел, самая частая зона подписей."""
    if not rows:
        return None
    out: dict[str, Any] = {}
    for k in ("captions_per_10s", "caption_words_avg", "caption_hold_avg_s", "typing_share", "face_share", "cuts_on_beat_share"):
        vals = [r[k] for r in rows if isinstance(r.get(k), (int, float))]
        out[k] = round(sum(vals) / len(vals), 2) if vals else None
    zones = [r["caption_zone"] for r in rows if r.get("caption_zone")]
    out["caption_zone"] = max(set(zones), key=zones.count) if zones else None
    return out


@app.get("/api/styles/{style_id}")
async def style_route(style_id: str) -> dict[str, Any]:
    return await to_thread.run_sync(style, style_id, limiter=_MEDIA_LIMITER)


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
        r["reading"] = _reading(r["id"])
        # креативный помощник (13.11): хук, сценарий, визуал, почему зашло, что взять — последний разбор
        r["creative"] = next((e["data"] for e in reversed(E.find("analysis.done", r["id"])) if e["data"].get("kind") == "creative"), None)
    moods = [e["data"] for r in refs for e in E.find("analysis.done", r["id"]) if e["data"].get("kind") == "moodboard"]
    motion = _rows("SELECT json_extract(motion, '$.class') AS c, count(*) AS n FROM shots WHERE ref IN (%s) AND motion IS NOT NULL "
                   "GROUP BY c ORDER BY n DESC" % ",".join("?" * len(refs)), *[r["id"] for r in refs]) if refs else []  # noqa: S608
    read = [r["reading"]["numbers"] for r in refs if r["reading"]]
    numbers = {"refs_read": len(read), "reading": _avg_numbers(read),
               "refs_analyzed": len(moods), "shots": sum(m.get("shots") or 0 for m in moods),
               "avg_shot": round(sum(m["avg_shot"] for m in moods if m.get("avg_shot")) / len(moods), 2) if moods else None,
               "camera": {m["c"]: m["n"] for m in motion}}
    eng = ENG.get(st["engine"]) if st["engine"] else None
    return {"style": st, "engine": {"id": eng["id"], "name": eng["name"]} if eng else None,
            "recipe": next((r for n in _names(st) if (r := _recipe(n, st["author"] or ""))), []), "numbers": numbers, "refs": refs,
            "patterns": _rows("SELECT p.*, sp.role FROM patterns p JOIN style_patterns sp ON sp.pattern = p.id WHERE sp.style = ?",
                              style_id),
            "rules": _rows("SELECT * FROM rules WHERE scope = ?", style_id),
            "factory_rules": _rows("SELECT id, text FROM rules WHERE scope = 'factory' AND status = 'approved' ORDER BY id"),
            "docs": _style_docs(style_id),
            "videos": [{**_video_extra(v), "feedback_list": _feedback(v["id"])} for v in _style_videos(st)]}


class NameIn(BaseModel):
    name: str


class ColorIn(BaseModel):
    color: str


@app.post("/api/styles/{style_id}/color")
def color_style(style_id: str, body: ColorIn) -> dict[str, Any]:
    """Её цвет стиля (t-style-colors, просьба 11.11, повтор 14.11) → params.color в Базе (style.versioned, версия та же)."""
    import re as _re
    _fresh()
    st = next((s for s in _styles_rows() if s["id"] == style_id), None)
    if not st:
        raise HTTPException(404, f"нет стиля {style_id}")
    if not _re.fullmatch(r"#[0-9a-fA-F]{6}", body.color):
        raise HTTPException(400, "цвет в виде #rrggbb")
    E.emit("style.versioned", style_id, {"version": st.get("version") or 1, "params": {"color": body.color.lower()}, "reason": "её цвет стиля в Студии"},
           actor="user", source="Студия: цвет стиля")
    return {"color": body.color.lower()}


@app.post("/api/styles/{style_id}/name")
@serialized(lambda *args, **kwargs: KNOWLEDGE / "style-names")
def rename_style(style_id: str, body: NameIn) -> dict[str, Any]:
    """Пользователь переименовал стиль → style.renamed в Базе и строка в knowledge/styles/README.md (чтобы Claude видел новое имя)."""
    _fresh()
    styles = _styles_rows()
    st = next((s for s in styles if s["id"] == style_id), None)
    if not st:
        raise HTTPException(404, f"нет стиля {style_id}")
    new = " ".join(body.name.split())
    if not new or len(new) > 80:
        raise HTTPException(400, "название: от 1 до 80 знаков")
    if new == st["name"]:
        return {"name": new}
    if any(s["name"].lower() == new.lower() for s in styles if s["id"] != style_id):
        raise HTTPException(409, f"стиль «{new}» уже есть — выберите другое название")
    E.emit("style.renamed", style_id, {"name": new, "previous": st["name"]}, actor="user", source="Студия: переименование стиля")
    doc = KNOWLEDGE / "styles" / "README.md"
    text = doc.read_text()
    line = f"- {datetime.now():%d.%m.%Y}: «{st['name']}» → «{new}» (`{style_id}`)\n"
    mark = "\n## Шаблон карточки стиля"
    atomic_text(doc, text.replace(mark, line + mark, 1) if mark in text else text + line)
    _fresh()
    return {"name": new}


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


class RefsIn(BaseModel):
    urls: list[str]
    approve_spend: bool = False


def _clean_urls(urls: list[str]) -> list[str]:
    """Ссылки без повторов; не ссылка или пусто — 400."""
    urls = list(dict.fromkeys(u.strip() for u in urls if u.strip()))
    bad = [u for u in urls if not u.startswith(("https://", "http://"))]
    if bad or not urls:
        raise HTTPException(400, f"нужны ссылки вида https://… ({', '.join(bad[:3]) or 'пусто'})")
    return urls


class NewStyleIn(BaseModel):
    name: str
    format: str  # разговорный динамичный / перечисление / …
    engine: str = "engine:real"
    urls: list[str] = []
    approve_spend: bool = False


@app.post("/api/styles")
def create_style(body: NewStyleIn) -> Any:
    """«Добавить стиль»: название + формат (+ ссылки на рефы) → style.created в Базе, ссылки — задачи очереди «скачать + разобрать».
    Стиль выбирается по формату ролика (правила 7.11). Файлы рефов — Входящие → «Скачать»/iCloud; ссылки Instagram платные — 402 без «да»."""
    from . import fetch as F
    _fresh()
    name, fmt = " ".join(body.name.split()), " ".join(body.format.split())
    if not name or len(name) > 80 or not fmt:
        raise HTTPException(400, "нужны название (до 80 знаков) и формат")
    sid = f"style:{slug(name)}"
    if _rows("SELECT id FROM styles WHERE id = ? OR lower(name) = lower(?)", sid, name):
        raise HTTPException(409, f"стиль «{name}» уже есть")
    urls = _clean_urls(body.urls) if any(u.strip() for u in body.urls) else []
    paid = [u for u in urls if isinstance(F.provider(u, None, False), F.ApifyInstagram)]
    if paid and not body.approve_spend:
        total = f"{len(paid) * 0.005:.3f}".replace(".", ",")
        return JSONResponse({"spend": f"Instagram скачивается через Apify: {len(paid)} шт. × около $0,005 = около ${total}."}, status_code=402)
    E.emit("style.created", sid, {"name": name, "engine": body.engine, "author": "пользователь", "version": 1,
                                  "params": {"format": fmt, "status": "новый"}}, actor="user", source="Студия: добавить стиль")
    _fresh()
    tasks = [_queue("fetch", [u, "--style", sid, "--analyze", *(["--approve-spend"] if u in paid else [])])["task"] for u in urls]
    return {"id": sid, "tasks": tasks, "count": len(tasks)}


@app.post("/api/styles/{style_id}/refs")
def add_style_refs(style_id: str, body: RefsIn) -> Any:
    """Добавить рефы к стилю списком ссылок: каждая — задача очереди «скачать + разобрать» с привязкой к стилю.
    Instagram платный (Apify): без «да» ничего не ставится, ответ 402 с числом платных ссылок и ценой."""
    from . import fetch as F
    _fresh()
    if not _rows("SELECT id FROM styles WHERE id = ?", style_id):
        raise HTTPException(404, f"нет стиля {style_id}")
    urls = _clean_urls(body.urls)
    paid = [u for u in urls if isinstance(F.provider(u, None, False), F.ApifyInstagram)]
    if paid and not body.approve_spend:
        total = f"{len(paid) * 0.005:.3f}".replace(".", ",")
        return JSONResponse({"spend": f"Instagram скачивается через Apify: {len(paid)} шт. × около $0,005 = около ${total}."},
                            status_code=402)
    tasks = [_queue("fetch", [u, "--style", style_id, "--analyze", *(["--approve-spend"] if u in paid else [])])["task"] for u in urls]
    return {"tasks": tasks, "count": len(tasks)}


@app.get("/api/styles/{style_id}/downloads")
def style_downloads(style_id: str) -> list[dict[str, Any]]:
    """Загрузки рефов стиля по ссылкам: состояние каждой (в очереди, идёт, готово, ошибка) и что получилось — видно после ухода со страницы."""
    return _downloads(style_id)


def _downloads(style_id: str) -> list[dict[str, Any]]:
    """Загрузки по ссылкам, где среди аргументов задачи есть style_id (id стиля или имя полки, например youtube)."""
    from . import queue
    _fresh()
    out: dict[str, dict[str, Any]] = {}
    for w in queue.waiting():
        if w["step"] == "fetch" and style_id in w["args"]:
            out[w["args"][0]] = {"url": w["args"][0], "state": "в очереди", "time": None}
    for e in E.find(("job.started", "job.finished", "job.failed")):
        d = e["data"]
        if d.get("step") != "fetch":
            continue
        if e["type"] == "job.started":
            if style_id not in d.get("args", []):
                continue
            url = d["args"][0]
            out[url] = {"url": url, "state": "качается и разбирается", "time": e["time"], "job": e["subject"]}
        else:
            item = next((v for v in out.values() if v.get("job") == e["subject"]), None)
            if item:
                item["state"] = "готово" if e["type"] == "job.finished" else "ошибка"
                item["error"] = str(d.get("error", ""))[-200:] if e["type"] == "job.failed" else None
    refs = {e["data"].get("url"): e["subject"] for e in E.find("reference.added") if e["data"].get("url")}
    for item in out.values():
        ref = refs.get(item["url"])
        if ref:
            item["ref"] = ref
            item["shots"] = _rows("SELECT count(*) AS n FROM shots WHERE ref = ?", ref)[0]["n"]
            item["keyframe"] = (_keyframes([ref], 1) or [{}])[0].get("keyframe")
    return sorted(out.values(), key=lambda v: v["time"] or "9", reverse=True)[:20]


YT = "youtube"  # полка вкладки YouTube (fetch.SHELVES), в Базе — предмет shelf:youtube
SHELF_YT = f"shelf:{YT}"


class LinksIn(BaseModel):
    urls: list[str]


@app.post("/api/youtube/refs")
def add_youtube_refs(body: LinksIn) -> Any:
    """Вкладка YouTube (architecture/youtube-tab-v0.1.md): ссылки на длинные ролики — в очередь по одной: скачать ≤ 720p, разобрать."""
    from . import fetch as F
    urls = _clean_urls(body.urls)
    if any(isinstance(F.provider(u, None, False), F.ApifyInstagram) for u in urls):
        raise HTTPException(400, "сюда — ссылки на YouTube; ролики Instagram добавляйте в стиль")
    tasks = [_queue("fetch", [u, "--shelf", YT, "--analyze"])["task"] for u in urls]
    return {"tasks": tasks, "count": len(tasks)}


_JSON: dict[str, tuple[float, Any]] = {}


def _json(path: str | None) -> Any:
    """JSON разбора с кэшем по времени изменения: полку опрашивают каждые 5 с, файлы меняются редко."""
    f = FACTORY / path if path else None
    if not f or not f.exists():
        return None
    m = f.stat().st_mtime
    if (hit := _JSON.get(path)) and hit[0] == m:
        return hit[1]
    _JSON[path] = (m, json.loads(f.read_text()))
    return _JSON[path][1]


def _shelf() -> list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]]:
    """Рефы полки: (строка refs, событие reference.added, разборы по виду) — одним проходом по журналу."""
    rows = _rows("SELECT r.id, r.url, r.author, r.path FROM shelf_refs s JOIN refs r ON r.id = s.ref WHERE s.shelf = ?", SHELF_YT)
    ids = {r["id"] for r in rows}
    added: dict[str, dict[str, Any]] = {}
    an: dict[str, dict[str, Any]] = {i: {} for i in ids}
    for e in E.find(("reference.added", "analysis.done")):
        if e["subject"] in ids:
            if e["type"] == "reference.added":
                added[e["subject"]] = e
            else:
                an[e["subject"]][e["data"]["kind"]] = e["data"]  # позднее перекрывает раннее
    return [(r, added[r["id"]], an[r["id"]]) for r in rows if r["id"] in added]


@app.get("/api/youtube")
async def youtube_shelf_route() -> dict[str, Any]:
    return await to_thread.run_sync(youtube_shelf, limiter=_MEDIA_LIMITER)


def youtube_shelf() -> dict[str, Any]:
    """Полка YouTube: ролики с цифрами монтажа (склейки, средний план, лицо, камера, текст в кадре) и загрузки в работе."""
    _fresh()
    items = []
    for r, added, an in _shelf():
        mb, rd = an.get("moodboard", {}), (an.get("reading") or {}).get("numbers", {})
        m = _json(mb.get("data_path")) or {}  # «штрихкод монтажа»: склейки долями длительности
        cuts = [round(c / m["duration"], 4) for c in m.get("cuts", [])] if m.get("duration") else []
        cam = dict(Counter(c["class"] for c in _json(an.get("camera", {}).get("data_path")) or []))
        thumb = copy_image(FACTORY / Path(r["path"]).parent / "thumb.jpg", f"thumbs/youtube/{slug(r['id'], 80)}.jpg") if r["path"] else None
        local = (FACTORY / r["path"]).resolve() if r["path"] else None
        # Исходный MP4 может содержать AV1: для просмотра в браузере предпочитаем H.264-копию.
        if local and (compatible := local.with_name(local.stem + ".browser.mp4")).is_file():
            local = compatible
        ref_root = (LIBRARY / "refs").resolve()
        playback = f"/files/refs/{local.relative_to(ref_root)}" if local and local.is_file() and local.is_relative_to(ref_root) else None
        items.append({"ref": r["id"], "url": r["url"], "author": r["author"], "title": added["data"].get("title"),
                      "playback_url": playback,
                      "duration": added["data"].get("duration"), "added": added["time"], "thumb": thumb,
                      "analyzed": bool(mb), "shots": mb.get("shots"), "avg_shot": mb.get("avg_shot"),
                      "median_shot": mb.get("median_shot"), "face_share": mb.get("face_share"),
                      "camera": cam, "reading": rd or None, "cuts": cuts,
                      "frames": _keyframes([r["id"]], 48),
                      "subtitles": (an.get("transcript") or {}).get("source") == "youtube-subs"})
    items.sort(key=lambda i: i["added"], reverse=True)
    references = {it["ref"]: it for it in items}
    projects = []
    for row in _rows(_VIDEOS_SQL + " ORDER BY changed DESC"):
        folder = FACTORY / "projects" / row["id"].removeprefix("video:").replace("/", "/videos/", 1)
        config = folder / "editorial.json"
        if config.is_file() and json.loads(config.read_text()).get("format") == "youtube":
            video = _video_extra(row)
            projects.append({"video": video, "reference": references.get(video.get("reference"))})
    return {"items": items, "projects": projects, "downloads": [d for d in _downloads(YT) if d["state"] != "готово"],
            "work": W.status(SHELF_YT)}


class NoteIn(BaseModel):
    text: str = ""


@app.post("/api/youtube/patterns")
def youtube_patterns(body: NoteIn) -> dict[str, Any]:
    """«Вывести приёмы»: заказ дежурному — агент на Sonnet читает выжимки разобранных роликов полки и предлагает паттерны."""
    _fresh()
    refs = [r["id"] for r, _, an in _shelf() if "moodboard" in an]
    if not refs:
        raise HTTPException(400, "на полке ещё нет разобранных роликов")
    cur = W.status(SHELF_YT)
    if cur and cur["stage"] not in ("done", "failed"):
        raise HTTPException(409, "приёмы уже выводятся — ход в карточке заказа")
    return {"work": W.request(SHELF_YT, "patterns", refs, body.text.strip())}


# ---------- Нарезка (architecture/clipper-v0.1.md): кандидаты-моменты длинных роликов и её решения ----------
VERDICTS = ("take", "skip", "later")


class ClipDecisionIn(BaseModel):
    clip: str
    verdict: str
    comment: str = ""


def _clips() -> list[dict[str, Any]]:
    """Кандидаты (clip.candidate) с последним решением (clip.decision): новое решение перекрывает старое, старые остаются в Базе."""
    last: dict[str, dict[str, Any]] = {}
    for d in E.find("clip.decision"):
        last[d["data"]["clip"]] = d
    out = []
    for c in E.find("clip.candidate"):
        d = last.get(c["subject"])
        out.append({"id": c["subject"], **c["data"], "length": c["data"]["t_to"] - c["data"]["t_from"],
                    "verdict": d["data"]["verdict"] if d else None, "comment": d["data"].get("comment", "") if d else "",
                    "decided": d["time"] if d else None})
    return out


@app.get("/api/clips")
async def clips_route() -> dict[str, Any]:
    return await to_thread.run_sync(clips, limiter=_MEDIA_LIMITER)


def clips() -> dict[str, Any]:
    """Страница «Нарезка»: источники и их кандидаты с последним решением; заказ «Отдать в работу» по источнику."""
    _fresh()
    by: dict[str, dict[str, Any]] = {}
    for c in _clips():
        s = c.pop("source")
        src = by.setdefault(s["id"], {**s, "clips": []})
        src["clips"].append(c)
    fmt_file = KNOWLEDGE / "clips" / "formats.json"  # 11.11 вечер: нарезки по форматам — «кафедра пастора» и «подкасты»
    fmts = json.loads(fmt_file.read_text(encoding="utf-8")) if fmt_file.is_file() else {}
    for s in by.values():
        s["format"] = fmts.get("sources", {}).get(s["id"], fmts.get("default", "podcast"))
        s["clips"].sort(key=lambda c: c["n"])  # № = место по итогу, как в таблице исследования
        for c in s["clips"]:  # готовая нарезка (tools/cut_clips.sh) показывается прямо в Студии
            # её решение 9.11: показываем одну версию, «ЭТОТ»; старые варианты остаются в папке, но не показываются
            tag = "" if s["id"].lower() == "dmqlbk4awmg" else s["id"].lower() + "-"  # имена файлов нарезки: у пастора без источника, у остальных с ним
            f = RENDERS / "ЧЕРНОВИКИ" / "нарезка" / f"нарезка-{tag}{c['n']:02d}-ЭТОТ.mp4"
            c["draft"] = f"/files/renders/ЧЕРНОВИКИ/нарезка/{f.name}" if f.is_file() else None
            ff = RENDERS / "ЧИСТОВЫЕ" / "нарезка" / f"нарезка-{tag}{c['n']:02d}.mp4"  # чистовой 1080, 10 Мбит/с (tools/final_render.py)
            c["final"] = f"/files/renders/ЧИСТОВЫЕ/нарезка/{ff.name}" if ff.is_file() else None
            c["variants"] = [{"name": v.stem.split("раскладка-")[-1], "url": f"/files/renders/ЧЕРНОВИКИ/нарезка/{v.name}"}
                             for v in sorted((RENDERS / "ЧЕРНОВИКИ" / "нарезка").glob(f"нарезка-{tag}{c['n']:02d}-раскладка-*.mp4"))]  # варианты раскладки кадра (10.11, два говорящих)
            ins = KNOWLEDGE / "clips" / f"inserts-{s['id']}.json"
            idir = _insert_dir(s["id"], c["n"])
            c["uploads"] = sorted(x.name for x in idir.iterdir() if x.suffix.lower() in VIDEO_EXT | {".png", ".jpg", ".jpeg", ".webp"}) if idir.is_dir() else []
            j = json.loads(ins.read_text(encoding="utf-8")) if ins.is_file() else {}
            v5f = KNOWLEDGE / "clips" / f"inserts-v5-{s['id']}.json"  # новые промпты 10.11 идут первыми
            j5 = json.loads(v5f.read_text(encoding="utf-8")) if v5f.is_file() else {}
            c["inserts"] = [{**i, "v": 5} for i in j5.get("inserts", []) if i["n"] == c["n"]] + [i for i in j.get("inserts", []) if i["n"] == c["n"]]
            tf = KNOWLEDGE / "clips" / f"thesis-{s['id']}.json"  # её правило 27: ключевая мысль и 3 варианта заголовка рядом с роликом
            th = json.loads(tf.read_text(encoding="utf-8")).get(str(c["n"]), {}) if tf.is_file() else {}
            c["thesis"], c["titles"] = th.get("thesis", ""), th.get("titles", [])
            c["stages"] = _clip_stages(c["id"])
            c["mark"] = _clip_mark(c["id"])
            c["styles"] = j.get("styles", {}) if c["inserts"] else {}
        s["thumb"] = copy_image(FACTORY / s["dir"] / "thumb.jpg", f"thumbs/clips/{slug(s['id'], 40)}.jpg")
        s["work"] = W.status(f"clip:{s['id'].lower()}")
    return {"sources": list(by.values())}


CLIP_STAGES = ("text", "inserts", "build")  # этапы ролика: каждый подтверждает она, следующий открывается после предыдущего


def _clip_stages(clip: str) -> dict[str, bool]:
    """Последнее событие clip.stage по каждому этапу (старые остаются в Базе)."""
    last: dict[str, bool] = {}
    for e in E.find("clip.stage", clip):
        last[e["data"]["stage"]] = bool(e["data"]["done"])
    return {k: last.get(k, False) for k in CLIP_STAGES}


MARKS = ("new", "wip", "ready", "problem")  # цвет блока вручную: серый / жёлтый / зелёный / красный


def _clip_mark(clip: str) -> str | None:
    """Её ручная отметка (последнее clip.mark); если нет, цвет считается по этапам."""
    ev = E.find("clip.mark", clip)
    return ev[-1]["data"]["mark"] if ev else None


class MarkIn(BaseModel):
    mark: str


@app.post("/api/clips/{source_id}/{n}/mark")
def clip_mark(source_id: str, n: int, body: MarkIn) -> dict[str, Any]:
    """Цвет блока ролика вручную (Студия → кружки): new / wip / ready / problem. Читается и Claude, и страницей."""
    clip = f"clip:{source_id.lower()}-{n:02d}"
    if body.mark not in MARKS:
        raise HTTPException(400, "отметка: new / wip / ready / problem")
    if not any(c["id"] == clip for c in _clips()):
        raise HTTPException(404, "нет такого момента")
    E.emit("clip.mark", clip, {"mark": body.mark}, actor="user", source="Студия: Нарезка")
    return {"mark": body.mark}


class StageIn(BaseModel):
    stage: str
    done: bool = True


@app.post("/api/clips/{source_id}/{n}/stage")
@serialized(lambda *args, **kwargs: CACHE / "clip-stage")
def clip_stage(source_id: str, n: int, body: StageIn) -> dict[str, Any]:
    """Подтвердить (или снять подтверждение) этапа ролика: текст → вставки → сборка. Этап открыт, только если подтверждён предыдущий."""
    clip = f"clip:{source_id.lower()}-{n:02d}"
    if body.stage not in CLIP_STAGES:
        raise HTTPException(400, "этап: text / inserts / build")
    if not any(c["id"] == clip for c in _clips()):
        raise HTTPException(404, "нет такого момента")
    cur = _clip_stages(clip)
    i = CLIP_STAGES.index(body.stage)
    if body.done and i > 0 and not cur[CLIP_STAGES[i - 1]]:
        raise HTTPException(400, "сначала подтвердите предыдущий этап")
    E.emit("clip.stage", clip, {"stage": body.stage, "done": body.done}, actor="user", source="Студия: Нарезка")
    return {"stages": _clip_stages(clip)}


@app.post("/api/clips/decision")
def clip_decision(body: ClipDecisionIn) -> dict[str, Any]:
    if body.verdict not in VERDICTS:
        raise HTTPException(400, "решение: take / skip / later")
    if not any(c["id"] == body.clip for c in _clips()):
        raise HTTPException(404, f"нет момента {body.clip}")
    ev = E.emit("clip.decision", body.clip, {"clip": body.clip, "verdict": body.verdict, **({"comment": body.comment.strip()} if body.comment.strip() else {})},
                actor="user", source="Студия: Нарезка")
    return {"event": ev["id"]}


def _insert_dir(source_id: str, n: int) -> Path:
    return FACTORY / "projects" / "dadaria-reels" / "media" / "clip-inserts" / source_id / f"{n:02d}"


@app.post("/api/clips/{source_id}/{n}/insert")
async def clip_insert_upload(source_id: str, n: int, request: Request, name: str = "insert.mp4") -> dict[str, Any]:
    """Загрузка вставки (сгенерированного видео/картинки) к моменту: тело запроса — файл. Кладёт в media/clip-inserts/<источник>/<№>/."""
    safe = slug(Path(name).stem, 60) + Path(name).suffix.lower()
    if Path(safe).suffix not in VIDEO_EXT | {".png", ".jpg", ".jpeg", ".webp"}:
        raise HTTPException(400, "нужен видеофайл или картинка")
    d = _insert_dir(source_id, n)
    d.mkdir(parents=True, exist_ok=True)
    data = await request.body()
    if not data:
        raise HTTPException(400, "пустой файл")
    await run_in_threadpool(atomic_bytes, d / safe, data)
    return {"file": safe}


class MontageIn(BaseModel):
    small_size: float = 40
    big_scale: float = 0.8
    red_share: float = 0.25
    inserts: dict[str, dict[str, float]] = {}


@app.get("/api/clips/{source_id}/{n}/montage")
def clip_montage(source_id: str, n: int) -> dict[str, Any]:
    """Параметры монтажа «ЭТОТ» момента, вставки (с их временем) и ход сборки."""
    d = _insert_dir(source_id, n)
    rd = lambda name, default: json.loads((d / name).read_text(encoding="utf-8")) if (d / name).is_file() else default  # noqa: E731
    return {"params": {"small_size": 40, "big_scale": 0.8, "red_share": 0.25, "inserts": {}, **rd("montage.json", {})},
            "inserts": rd("inserts.json", []), "status": rd("status.json", {"state": "idle", "text": "", "pct": 0})}


@app.put("/api/clips/{source_id}/{n}/montage")
@serialized(lambda *args, **kwargs: CACHE / "clip-montage")
def clip_montage_save(source_id: str, n: int, body: MontageIn) -> dict[str, Any]:
    d = _insert_dir(source_id, n)
    d.mkdir(parents=True, exist_ok=True)
    f = d / "montage.json"
    cur = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    atomic_text(f, json.dumps({**cur, **body.model_dump()}, ensure_ascii=False, indent=1), encoding="utf-8")  # слиянием: стили (cap_mode, stickers…) не теряются
    return {"ok": True}


@app.post("/api/clips/{source_id}/{n}/render")
@serialized(lambda *args, **kwargs: CACHE / "clip-render")
def clip_render(source_id: str, n: int) -> dict[str, Any]:
    """Пересобрать нарезку «ЭТОТ» (фоном: tools/etot_build.py). Один рендер за раз."""
    d = _insert_dir(source_id, n)
    stf = d / "status.json"
    if stf.is_file() and json.loads(stf.read_text(encoding="utf-8")).get("state") == "run" and subprocess.run(["pgrep", "-f", "etot_build.py"], capture_output=True).stdout:
        raise HTTPException(409, "сборка уже идёт")
    c = next((c for c in _clips() if c["id"] == f"clip:{source_id.lower()}-{n:02d}"), None)
    if not c:
        raise HTTPException(404, "нет такого момента")
    d.mkdir(parents=True, exist_ok=True)
    atomic_text(stf, json.dumps({"state": "run", "text": "запуск", "pct": 1}))
    subprocess.Popen(["python3", str(FACTORY / "tools" / "etot_build.py"), source_id, str(n), str(c["t_from"]), str(c["t_to"])],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return {"started": True}


def _etot_fix() -> dict[str, str]:
    """Автоподмены слов из tools/etot_build.py (FIX), чтобы редактор показывал то же, что видит сборка."""
    import re
    m = re.search(r"^FIX = (\{.*\})$", (FACTORY / "tools" / "etot_build.py").read_text(encoding="utf-8"), re.M)
    return __import__("ast").literal_eval(m.group(1)) if m else {}


class TranscriptIn(BaseModel):
    words: list[str]


class NoteIn(BaseModel):
    text: str


@app.get("/api/clips/{source_id}/{n}/transcript")
def clip_transcript(source_id: str, n: int) -> dict[str, Any]:
    """Слова, которые услышала нейронка (words.json), с её правками (words.edited.json) поверх; таймкоды не меняются."""
    d = _insert_dir(source_id, n)
    src, ed = d / "words.json", d / "words.edited.json"
    if not src.is_file():
        return {"words": [], "edited": False}
    raw = json.loads(src.read_text(encoding="utf-8"))
    fix = _etot_fix()
    texts = json.loads(ed.read_text(encoding="utf-8")) if ed.is_file() else [fix.get(w["text"].strip(), w["text"].strip()) for w in raw]
    return {"words": [{"t": t, "from": round(w["startMs"] / 1000, 2), "orig": w["text"].strip()} for t, w in zip(texts, raw)], "edited": ed.is_file()}


@app.put("/api/clips/{source_id}/{n}/transcript")
def clip_transcript_save(source_id: str, n: int, body: TranscriptIn) -> dict[str, Any]:
    """Сохранить правку текста (по слову на позицию) → База clip.transcript_edit → пересборка субтитров."""
    d = _insert_dir(source_id, n)
    src = d / "words.json"
    if not src.is_file():
        raise HTTPException(404, "расшифровки этого момента ещё нет")
    raw = json.loads(src.read_text(encoding="utf-8"))
    if len(body.words) != len(raw):
        raise HTTPException(400, "число слов должно совпадать; склеивать и делить слова нельзя, только править текст")
    words = [t.strip() for t in body.words]
    changed = [{"i": i, "was": w["text"].strip(), "now": t} for i, (w, t) in enumerate(zip(raw, words)) if w["text"].strip() != t]
    atomic_text(d / "words.edited.json", json.dumps(words, ensure_ascii=False), encoding="utf-8")
    ev = E.emit("clip.transcript_edit", f"clip:{source_id.lower()}-{n:02d}", {"changed": changed[:200], "count": len(changed)},
                actor="user", source="Студия: Нарезка")
    return {"event": ev["id"], "changed": len(changed)}


@app.post("/api/clips/{source_id}/{n}/notes")
def clip_note(source_id: str, n: int, body: NoteIn) -> dict[str, Any]:
    """«Правки к ролику»: дословно в Базу (clip.note) и заказом дежурному (kind clip, note)."""
    text = body.text.strip()
    if not text:
        raise HTTPException(400, "пустая правка")
    clip = f"clip:{source_id.lower()}-{n:02d}"
    if not any(c["id"] == clip for c in _clips()):
        raise HTTPException(404, "нет такого момента")
    ev = E.emit("clip.note", clip, {"text": text}, actor="user", source="Студия: Нарезка")
    subj = f"clip:{source_id.lower()}-{n:02d}-note"
    cur = W.status(subj)
    if not cur or cur["stage"] != "requested":  # новая правка = новый заказ, если прежний уже взят: иначе она терялась (10.11)
        W.request(subj, "clip", [clip], note=text)
    return {"event": ev["id"], "work": W.status(subj)}


@app.get("/api/clips/{source_id}/{n}/notes")
def clip_notes(source_id: str, n: int) -> dict[str, Any]:
    clip = f"clip:{source_id.lower()}-{n:02d}"
    from . import notes as N
    res = N._resolutions()
    return {"notes": [{"id": e["id"], "text": e["data"]["quote"], "time": e["time"], **N.state(e, res)}
                      for e in reversed(E.find("clip.note", clip))],
            "work": W.status(f"{clip}-note")}


@app.post("/api/clips/{source_id}/notes-all")
def clips_note_all(source_id: str, body: NoteIn) -> dict[str, Any]:
    """«Общие правки» на все нарезки источника: База (clip.note, scope all), правило в knowledge/rules/clips-general.md, заказ дежурному."""
    text = body.text.strip()
    if not text:
        raise HTTPException(400, "пустая правка")
    subj = f"clip:{source_id.lower()}"
    ev = E.emit("clip.note", subj, {"text": text, "scope": "all"}, actor="user", source="Студия: Нарезка")
    rules = KNOWLEDGE / "rules" / "clips-general.md"
    with file_lock(rules):
        if not rules.is_file():
            atomic_text(rules, "# Общие правки к нарезкам (её слова из Студии, применяются ко всем роликам)\n\nДобавляется сверху вниз, старое не стирается.\n\n", encoding="utf-8")
        with rules.open("a", encoding="utf-8") as f:
            f.write(f"- {datetime.now():%d.%m.%Y} ({source_id}): {text}\n")
    cur = W.status(f"{subj}-all")
    if not cur or cur["stage"] != "requested":
        W.request(f"{subj}-all", "clip", [subj], note=text)
    return {"event": ev["id"]}


@app.post("/api/clips/{source_id}/work")
def clips_work(source_id: str) -> dict[str, Any]:
    """«Отдать в работу»: одобренные моменты источника одним заказом (kind clip) → work.requested. Ничего тяжёлого не запускает."""
    _fresh()
    sid = f"clip:{source_id.lower()}"
    items = [c["id"] for c in _clips() if c["id"].startswith(sid + "-") and c["verdict"] == "take"]
    if not items:
        raise HTTPException(400, "нет одобренных моментов: нажмите «Берём» хотя бы у одного")
    cur = W.status(sid)
    if cur and cur["stage"] not in ("done", "failed"):
        raise HTTPException(409, "заказ уже в работе — ход виден на странице")
    W.request(sid, "clip", items)
    return {"work": W.status(sid)}


def _feedback(video_id: str) -> list[dict[str, Any]]:
    rows = _rows("SELECT f.event, f.kind, f.quote, f.time, json_extract(e.data, '$.timecode') AS timecode, "
                 "json_extract(e.data, '$.done') AS done, json_extract(e.data, '$.at') AS at, json_extract(e.data, '$.target') AS target FROM feedback f JOIN events e ON e.id = f.event "
                 "WHERE f.subject = ? ORDER BY f.time DESC", video_id)
    # 16.11 (ревизия Г1, её «она учитывается или нет?»): след правки — получена → в работе → в черновике N → сделано / отклонено
    from . import notes as N
    res = N._resolutions()
    vers = [(v["time"], str(v["data"].get("version", "")).split(" — ")[0]) for v in E.find("video.version_rendered", video_id)]
    for r in rows:
        st = N.state({"id": r["event"], "subject": video_id}, res)
        done_t = st["resolved"] or "9"
        after = next((name for t, name in reversed(vers) if r["time"] < t <= done_t), None)  # последняя версия до закрытия правки
        r["trail"] = {"status": st["status"], "what": st["what"], "in_version": st.get("version") or after, "resolved": st["resolved"]}
    return rows


def _latest_render(video_id: str) -> tuple[Path | None, dict[str, Any] | None]:
    """Последний существующий файл ролика и его событие версии."""
    for e in reversed(E.find("video.version_rendered", video_id)):
        f = Path(e["data"].get("path", "")).expanduser()
        if f.is_file():
            return f, e
    return None, None


def _secs(tc: str | None) -> float | None:
    """«1:22» / «0:04» / «13,6» → секунды."""
    if not tc:
        return None
    try:
        if ":" in tc:
            m, s = tc.split(":", 1)
            return int(m) * 60 + float(s.replace(",", "."))
        return float(tc.replace(",", "."))
    except ValueError:
        return None


def _ins_label(i: dict[str, Any]) -> str:
    m = (i.get("media") or [{}])[0]
    return (m.get("label") or i.get("caption") or i.get("text") or (str(i["value"]) if i.get("value") else "")
            or Path(m.get("src", "")).stem or i.get("kind", "вставка"))


INSERT_NAMES = {"card": "окно", "fan": "веер", "beforeafter": "до/после", "number": "цифра", "chart": "график", "banned": "блок",
                "comment": "комментарий", "screen": "скрин", "full": "на весь экран"}


@serialized(lambda *args, **kwargs: CACHE / "video-overrides")
def _auto_rebuild(video_id: str, patch: dict[str, Any], event_id: str, what: str) -> str:
    """Выбор пользователя (шрифт, вставка из вариантов) применяется скриптом без Claude (решение 6.11 «меньше токенов»):
    <план>.overrides.json ← patch, заказ kind auto сразу взят скриптом (сторож чата не будит Claude), в очередь — rebuild."""
    last = next((e["data"] for e in reversed(E.find("video.version_rendered", video_id))
                 if e["data"].get("composition") and e["data"].get("plan_script") and e["data"].get("plan_path")), None)
    if not last:
        return "выбор записан; пересоберёт Claude (у ролика нет пересборки скриптом)"
    ov_file = (FACTORY / last["plan_path"]).with_suffix(".overrides.json")
    ov = json.loads(ov_file.read_text()) if ov_file.exists() else {}
    if "font" in patch:
        ov["font"] = patch["font"]
    for k, v in (patch.get("inserts") or {}).items():
        ov.setdefault("inserts", {})[str(k)] = v
    atomic_text(ov_file, json.dumps(ov, ensure_ascii=False, indent=1))
    cur = W.status(video_id)
    if cur and cur["stage"] not in ("done", "failed"):
        return "выбор записан; войдёт в текущую переделку"
    req = W.request(video_id, "auto", [event_id], what)
    W.update(req["id"], "taken", 6, "пересобирает скрипт, без Claude", actor="script:factory studio")
    _queue("rebuild", [video_id, "--work", req["id"]])
    return "пересобираю по вашему выбору — статус в карточке"


# ---------- «фраза → вставка → почему» (её правка 12.11, t-inserts-plan-ui): план вставок до монтажа ----------
def _video_clip_dir(video_id: str) -> Path:
    """video:dadaria-reels/<имя> → папка нарезки <имя>/01 (ролики reel_make)."""
    name = video_id.split("/", 1)[-1]
    return _insert_dir(name, 1)


def _plan_read(d: Path) -> dict[str, Any]:
    f = d / "inserts.plan.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {"items": []}


@app.get("/api/videos/{video_id:path}/inserts-plan")
def inserts_plan(video_id: str) -> dict[str, Any]:
    d = _video_clip_dir(video_id)
    plan = _plan_read(d)
    name = video_id.split("/", 1)[-1]
    for it in plan["items"]:
        if it.get("file") and (d / it["file"]).is_file():
            it["url"] = f"/api/clips/{name}/1/file/{it['file']}"
    items = plan["items"]
    nf = d / "norm.json"  # состав стиля для этого ролика (reel_make prep): длина и сколько вставок нужно по образцу — 14.11 она согласовала 8, не зная, что ролик 99 с
    norm = json.loads(nf.read_text(encoding="utf-8")) if nf.is_file() else None
    return {"items": items, "total": len(items), "decided": sum(1 for i in items if i.get("verdict")), "exists": bool(items), "norm": norm}


class PickIn(BaseModel):
    verdict: str  # yes | no | own
    text: str = ""


@app.post("/api/videos/{video_id:path}/inserts-plan/{item_id}")
@serialized(lambda *args, **kwargs: CACHE / "inserts-plan")
def inserts_pick(video_id: str, item_id: str, body: PickIn) -> dict[str, Any]:
    """Её ответ на предложение вставки → план и База (decision.recorded kind insert_pick: фраза → что хотела)."""
    if body.verdict not in ("yes", "no", "own"):
        raise HTTPException(400, "verdict: yes | no | own")
    if body.verdict == "own" and not body.text.strip():
        raise HTTPException(400, "напишите свою задумку")
    d = _video_clip_dir(video_id)
    plan = _plan_read(d)
    it = next((i for i in plan["items"] if i["id"] == item_id), None)
    if not it:
        raise HTTPException(404, "нет такой вставки")
    it["verdict"], it["own"] = body.verdict, body.text.strip()
    atomic_text(d / "inserts.plan.json", json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    E.emit("decision.recorded", video_id, {"topic": "вставка к фразе", "quote": f"«{it.get('phrase', '')}» → " + ({"yes": "беру: ", "no": "убрать: ", "own": "своя: "}[body.verdict]) + (it["own"] or it.get("scene", "")), "kind": "insert_pick", "phrase": it.get("phrase", ""), "context": it.get("context", ""),
                                            "scene": it.get("scene", ""), "verdict": body.verdict, "own": it["own"], "item": item_id},
           actor="user", source="Студия: вставки")
    return {"ok": True}


@app.get("/api/clips/{source_id}/{n}/file/{fname}")
def clip_file(source_id: str, n: int, fname: str) -> FileResponse:
    """Картинка/видео вставки из папки нарезки (для экрана «фраза → вставка»)."""
    return _served(_insert_dir(source_id, n), fname)


# ---------- пакет к ролику: описание + музыка (t-reel-package) ----------
@app.get("/api/videos/{video_id:path}/package")
def video_package(video_id: str) -> dict[str, Any]:
    """projects/<проект>/videos/<ролик>/package.json: описание для выкладки (скопировать) и музыка с причиной."""
    proj, _, name = video_id.removeprefix("video:").partition("/")
    f = FACTORY / "projects" / proj / "videos" / name / "package.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


# ---------- «Готовые»: чистовик и описания под площадки (ревизия 16.11, исследование «как строятся студии» п. 1) ----------
PLATFORMS = {
    "instagram": "Instagram", "tiktok": "TikTok", "shorts": "YouTube Shorts",
    "linkedin": "LinkedIn", "vk": "ВК", "facebook": "Facebook",
}


@lru_cache(maxsize=1)
def _flow_rows(signature: tuple) -> list[dict[str, Any]]:
    from .flow import rows
    return rows()


@app.get("/api/flow")
def flow() -> dict[str, Any]:
    """Поток одной строкой для Студии (ревизия 16.11): сколько принято, сколько часов до «нормальный», сколько в норме. Считает `video flow`."""
    rows = _flow_rows(E.journal().signature())
    done = sorted(x["to_ok_h"] for x in rows if x["to_ok_h"] is not None)
    return {"total": len(rows), "accepted": len(done), "median_h": done[len(done) // 2] if done else None,
            "in_norm": sum(1 for x in rows if x["to_ok_h"] is not None and not x["over"]),
            "drafts_avg": round(sum(x["drafts"] for x in rows) / len(rows), 1) if rows else None}


@app.get("/api/shipped")
async def shipped_route() -> dict[str, Any]:
    return await to_thread.run_sync(shipped, limiter=_MEDIA_LIMITER)


def shipped() -> dict[str, Any]:
    """Ролики с чистовиком и её оценкой «нормальный» и выше: скачать и описание под каждую площадку (package.json → captions)."""
    _fresh()
    out = []
    for v in (_video_extra(r) for r in _rows(_VIDEOS_SQL + " ORDER BY changed DESC")):
        if not v.get("final") or v.get("mark") not in ("best", "good", "ok") or v.get("format") == "youtube":
            continue
        pk = video_package(v["id"])
        caps = pk.get("captions") or ({"instagram": pk["caption"]} if pk.get("caption") else {})
        col = [e["data"].get("color") for e in E.find("decision.recorded", v["id"]) if e["data"].get("kind") == "card_color"]
        pub = [e["data"] for e in E.find("decision.recorded", v["id"]) if e["data"].get("kind") == "publish"]
        last = pub[-1] if pub else {}
        out.append({"id": v["id"], "title": v["title"], "mark": v["mark"], "cover": v.get("cover"), "final": v["final"],
                    "changed": v.get("changed"), "captions": caps, "music": pk.get("music"), "color": col[-1] if col else "",
                    "plan_date": last.get("date") or "", "posted": last.get("posted") or ""})
    return {"platforms": PLATFORMS, "videos": out}


CARD_COLORS = {"": "без цвета", "green": "зелёный", "yellow": "жёлтый", "red": "красный", "blue": "синий", "purple": "фиолетовый"}


class ColorIn(BaseModel):
    color: str


@app.post("/api/shipped/{video_id:path}/color")
def shipped_color(video_id: str, body: ColorIn) -> dict[str, Any]:
    """Цвет карточки на «Готовых» (её просьба 16.11: «в готовых ещё цветами карточки выделять») — событие в Базе."""
    if body.color not in CARD_COLORS:
        raise HTTPException(400, "цвет из списка")
    E.emit("decision.recorded", video_id, {"topic": "цвет карточки", "quote": f"цвет: {CARD_COLORS[body.color]}", "kind": "card_color",
                                           "color": body.color}, actor="user", source="Студия: Готовые")
    return {"ok": True}


class PublishIn(BaseModel):
    date: str = ""     # ГГГГ-ММ-ДД — когда выкладывать
    posted: str = ""   # ГГГГ-ММ-ДД — когда выложила; "" — ещё нет


@app.post("/api/shipped/{video_id:path}/publish")
def shipped_publish(video_id: str, body: PublishIn) -> dict[str, Any]:
    """Календарь публикаций (t-publish-calendar, 17.11): дата выкладки и отметка «выложила» — событие в Базе."""
    E.emit("decision.recorded", video_id, {"topic": "календарь публикаций", "kind": "publish", "date": body.date, "posted": body.posted,
                                           "quote": f"дата {body.date or '—'}, выложила {body.posted or 'нет'}"}, actor="user", source="Студия: Готовые")
    return {"ok": True}


# ---------- выкладка: что вышло и стоит по всем сетям (t-publish-calendar) ----------

@app.get("/api/publishing")
def publishing_calendar() -> dict[str, Any]:
    """История публикаций из published.jsonl + кэш расписания Metricool."""
    pub_path = KNOWLEDGE / "me" / "published.jsonl"
    published: list[dict[str, Any]] = []
    if pub_path.exists():
        for line in pub_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                published.append(json.loads(line))
    published.sort(key=lambda x: x.get("date", ""), reverse=True)

    cache_path = KNOWLEDGE / "me" / "metricool-schedule-cache.json"
    scheduled: dict[str, Any] = {"posts": [], "fetched": ""}
    if cache_path.exists():
        try:
            scheduled = json.loads(cache_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    return {"published": published, "scheduled": scheduled}


# ---------- субтитры: размер и шрифт сама (t-caption-size-ui) ----------
CAP_FONTS = {"inter": "Inter", "montserrat": "Montserrat", "playfair": "Playfair (антиква)"}


@app.get("/api/videos/{video_id:path}/captions")
def captions_get(video_id: str) -> dict[str, Any]:
    f = _video_clip_dir(video_id) / "montage.json"
    m = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    return {"exists": f.is_file(), "size": m.get("small_size", 40), "font": m.get("cap_font") or "inter", "fonts": CAP_FONTS,
            "y": round((m.get("capY") or 0.40) * 100),  # высота подписи, % от верха кадра (её просьба 15.11: «могла бы сама двигать»)
            "status": json.loads((f.parent / "status.json").read_text(encoding="utf-8")) if (f.parent / "status.json").is_file() else None}


class CapIn(BaseModel):
    size: float
    font: str
    y: float | None = None


@app.post("/api/videos/{video_id:path}/captions")
@serialized(lambda *args, **kwargs: CACHE / "captions")
def captions_set(video_id: str, body: CapIn) -> dict[str, Any]:
    """Сохранить размер/шрифт в montage.json (слиянием) и пересобрать черновик фоном (tools/reel_make.py build)."""
    if body.font not in CAP_FONTS or not 20 <= body.size <= 120:
        raise HTTPException(400, "размер 20–120, шрифт из списка")
    if subprocess.run(["pgrep", "-f", "etot_build.py"], capture_output=True).stdout:
        raise HTTPException(409, "сборка уже идёт, подождите")
    d = _video_clip_dir(video_id)
    f = d / "montage.json"
    if not f.is_file():
        raise HTTPException(404, "у ролика нет параметров монтажа")
    m = json.loads(f.read_text(encoding="utf-8"))
    m["small_size"], m["cap_font"] = round(body.size), body.font
    if body.y is not None:
        if not 8 <= body.y <= 85:
            raise HTTPException(400, "высота подписи 8–85 % от верха")
        m["capY"] = round(body.y / 100, 3)
    atomic_text(f, json.dumps(m, ensure_ascii=False, indent=1))
    E.emit("decision.recorded", video_id, {"topic": "субтитры", "quote": f"размер {round(body.size)}, шрифт {CAP_FONTS[body.font]}" + (f", высота {round(body.y)} %" if body.y is not None else ""), "kind": "captions", "size": round(body.size), "font": body.font}, actor="user", source="Студия: субтитры")
    atomic_text(d / "status.json", json.dumps({"state": "run", "text": "пересборка с новыми субтитрами", "pct": 1}, ensure_ascii=False))
    name = video_id.split("/", 1)[-1]
    subprocess.Popen(["python3", str(FACTORY / "tools" / "reel_make.py"), "build", name, "--version",
                      f"субтитры {round(body.size)} {CAP_FONTS[body.font]}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True, cwd=FACTORY)
    return {"started": True}


@app.get("/api/videos/{video_id:path}/timeline")
def timeline(video_id: str) -> dict[str, Any]:
    """Таймлайн ролика для «Разбора»: дорожки из плана (подписи, вставки, окна, музыка), правки и вопросы на своих секундах."""
    f, ev = _latest_render(video_id)
    plan_rel = (ev or {}).get("data", {}).get("plan_path") or ""
    plan_file = (FACTORY / plan_rel) if plan_rel and not Path(plan_rel).is_absolute() else Path(plan_rel) if plan_rel else None
    plan = json.loads(plan_file.read_text()) if plan_file and plan_file.is_file() else None
    out: dict[str, Any] = {"version": (ev or {}).get("data", {}).get("version"), "has_plan": bool(plan), "duration": None,
                           "captions": [], "inserts": [], "windows": [], "music": None}
    if f:
        out["duration"] = _probe_seconds(f) or None
    if plan and "caps" in plan and "dur" in plan:
        out["duration"] = out["duration"] or plan["dur"]
        out["captions"] = [{"from": c["s"], "to": c["e"], "accent": False, "text": c["t"]} for c in plan["caps"]]
        out["inserts"] = [{"n": n, "from": i["s"], "to": i["e"], "kind": "insert", "kind_name": "вставка",
                           "label": Path(i["src"]).stem} for n, i in enumerate(plan.get("inserts", []))]
        out["windows"] = [{"from": i["s"], "to": i["e"], "kind": "motion", "label": "Remotion"}
                          for i in [*plan.get("motion", []), *([plan["montage"]] if plan.get("montage") else [])]]
    elif plan:
        out["duration"] = out["duration"] or plan["duration"] + plan.get("end", {}).get("hold", 0)
        out["captions"] = [{"from": p["from"], "to": p["to"], "accent": p["accent"], "text": " ".join(w["text"] for w in p["words"])}
                           for p in plan.get("phrases", [])]
        out["inserts"] = [{"n": n, "from": i["from"], "to": i["to"], "kind": i.get("kind", "insert"), "kind_name": INSERT_NAMES.get(i.get("kind", "insert"), "вставка"),
                           "label": _ins_label(i)} for n, i in enumerate(plan.get("inserts", []))]
        out["windows"] = [{"from": w["from"], "to": w["to"], "kind": w["kind"], "label": w.get("title", "")} for w in plan.get("windows", [])]
        if plan.get("music"):
            out["music"] = {"name": Path(plan["music"]["src"]).stem, "volume": plan["music"]["volume"]}
    out["comments"] = [{"event": c["event"], "at": c.get("at") if c.get("at") is not None else _secs(c.get("timecode")), "quote": c["quote"],
                        "target": json.loads(c["target"]) if c.get("target") else None} for c in _feedback(video_id)]
    out["questions"] = [{"id": q["id"], "at": q["at"], "to": q.get("to"), "text": q["text"], "kind": q["kind"], "answered": q["answer"] is not None}
                        for q in _questions(video_id) if q["at"] is not None]
    return out


@app.get("/api/videos/{video_id:path}/strip")
async def strip_route(video_id: str, n: int = 48) -> FileResponse:
    return await to_thread.run_sync(strip, video_id, n, limiter=_MEDIA_LIMITER)


def strip(video_id: str, n: int = 48) -> FileResponse:
    """Лента кадров ролика одной картинкой (n кадров по 90 px в высоту, равномерно), кэш .cache/strips/ по файлу и его времени."""
    f, _ = _latest_render(video_id)
    if not f:
        raise HTTPException(404, "у ролика нет файла")
    n = max(8, min(n, 120))
    key = hashlib.sha1(f"{f}|{f.stat().st_mtime}|{n}".encode()).hexdigest()[:16]
    dst = CACHE / "strips" / f"{key}.jpg"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with file_lock(dst):
        if not dst.exists():
            try:
                dur = _probe_seconds(f)
                if dur <= 0:
                    raise HTTPException(422, "не удалось определить длительность ролика")
                with replacement(dst) as tmp:
                    subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf",
                                    f"fps={n / dur},scale=-2:90,tile={n}x1", "-frames:v", "1", "-q:v", "5",
                                    "-y", str(tmp)], capture_output=True, timeout=120, check=True)
                    if not tmp.stat().st_size:
                        raise HTTPException(502, "не удалось собрать ленту кадров")
            except subprocess.TimeoutExpired as e:
                raise HTTPException(504, "истекло время сборки ленты кадров") from e
            except (OSError, subprocess.CalledProcessError) as e:
                raise HTTPException(502, "не удалось собрать ленту кадров") from e
    return FileResponse(dst)


@app.get("/api/videos/{video_id:path}/work")
def work_status(video_id: str) -> dict[str, Any]:
    """Статус заказа ролика для опроса Студией (раз в 15 с, пока ролик в работе)."""
    return {"work": W.status(video_id), "unsent": _unsent(video_id), "claude_alive": W.alive()}


@app.get("/api/videos/{video_id:path}")
async def video_route(video_id: str) -> dict[str, Any]:
    return await to_thread.run_sync(video, video_id, limiter=_MEDIA_LIMITER)


def video(video_id: str) -> dict[str, Any]:
    """Ролик: версии с файлами (только из папки «Ролики»), комментарии и правки."""
    _fresh()
    found = _rows(_VIDEOS_SQL + " WHERE v.id = ?", video_id)
    if not found:
        raise HTTPException(404, f"нет ролика {video_id}")
    versions = []
    for e in E.find("video.version_rendered", video_id):
        path = Path(e["data"]["path"]).expanduser()
        rel_path = path.relative_to(RENDERS) if path.is_absolute() and path.is_relative_to(RENDERS) else None
        versions.append({"version": e["data"]["version"], "kind": e["data"]["kind"], "time": e["time"],
                         "url": f"/files/renders/{rel_path}" if rel_path and path.exists() else None})
    return {"video": _video_extra(found[0]), "versions": versions[::-1], "feedback": _feedback(video_id)}


class CommentIn(BaseModel):
    text: str
    kind: str = "note"  # note — одним предложением, Claude сам разложит на «хорошо» и «исправить»; like/fix — уже разложено
    timecode: str = ""
    at: float | None = None  # секунда с таймлайна «Разбора»
    target: dict[str, Any] | None = None  # к чему правка: {kind: insert|caption|window, n?, from, to, label}


@serialized(lambda *args, **kwargs: KNOWLEDGE / "video-passports")
def _passport_note(video_id: str, quote: str, timecode: str) -> None:
    """Комментарий из Студии — строкой в таблицу «Правки пользователя» паспорта ролика (дословно, с датой): правило CLAUDE.md."""
    from .paths import PROJECTS
    project, _, name = video_id.removeprefix("video:").partition("/")
    passport = PROJECTS / project / "videos" / name / "PASSPORT.md"
    if not name or not passport.is_file():
        return
    lines = passport.read_text().split("\n")
    head = next((i for i, ln in enumerate(lines) if ln.startswith("## Правки пользователя")), None)
    row = f"| {datetime.now():%d.%m} | {timecode or 'весь'} | «{quote.replace('|', '/')}» (Студия; Claude разберёт: хорошо/исправить) |  |  |"
    if head is None:
        lines += ["", "## Правки пользователя", "| Дата | Таймкод | Правка | Что сделано | Версия |", "|---|---|---|---|---|", row]
    else:
        end = head + 1
        while end < len(lines) and not lines[end].strip():  # пустые строки между заголовком и таблицей
            end += 1
        while end < len(lines) and lines[end].startswith("|"):  # до конца таблицы
            end += 1
        lines.insert(end, row)
    atomic_text(passport, "\n".join(lines))


@app.post("/api/videos/{video_id:path}/comments")
def add_comment(video_id: str, body: CommentIn) -> dict[str, Any]:
    """Комментарий пользователя к ролику → feedback.said в Базе + строка в паспорте ролика; правка сразу уходит заказом
    (с 11.11, раньше ждала кнопки «Отдать в работу» и терялась), похвала («like») — только на заметку."""
    _fresh()
    if not _rows("SELECT id FROM videos WHERE id = ?", video_id):
        raise HTTPException(404, f"нет ролика {video_id}")
    if body.kind not in ("note", "like", "fix") or not body.text.strip():
        raise HTTPException(400, "нужен текст комментария")
    tc = body.timecode.strip() or (f"{int(body.at // 60)}:{body.at % 60:04.1f}" if body.at is not None else "")
    data = {"quote": body.text.strip(), "kind": body.kind, **({"timecode": tc} if tc else {}),
            **({"at": round(body.at, 2)} if body.at is not None else {}), **({"target": body.target} if body.target else {})}
    # 12.11: одна правка записывалась 6 раз (повторные нажатия) — та же правка к ролику за 2 минуты не пишется снова
    now = datetime.now().astimezone()
    for old in reversed(E.find("feedback.said", video_id)):
        if old["data"].get("quote") == data["quote"] and (now - datetime.fromisoformat(old["time"])).total_seconds() < 120:
            return {"event": old["id"], "message": "эта правка уже записана"}
    ev = E.emit("feedback.said", video_id, data, actor="user", source="Студия: комментарий к ролику")
    where = f"{tc} {body.target.get('label', '')}".strip() if body.target else tc
    _passport_note(video_id, data["quote"], where)
    # 24.11 её «добавь это именно в код»: каждая правка сразу в общий входящий список правил монтажа;
    # tools/feedback_gate.py не даёт черновику уйти в «Мне», пока правка не разобрана в правило/проверку
    if body.kind != "like":
        # Если текст правки уже покрыт знакомым правилом — помечаем [~] (не блокирует gate), иначе [ ] (требует разбора)
        quote_lc = data["quote"].lower()
        _KNOWN_RULES = ["во-перв", "во перв", "первое", "второе", "третье", "во вторых", "в третьих",
                        "шрифт", "заголовок", "ключев", "вставка", "перечислен", "цифр", "музык",
                        "склейк", "щелчк", "голос", "звук", "subtitr", "числ", "скрин", "галере"]
        marker = "[~]" if any(k in quote_lc for k in _KNOWN_RULES) else "[ ]"
        with open(KNOWLEDGE / "rules" / "feedback-inbox.md", "a") as f:
            f.write(f"- {marker} {now:%d.%m %H:%M} {video_id} {where}: {data['quote'].replace(chr(10), ' ')} — {ev['id']}\n")
    msg = _to_work(video_id, "rework") if body.kind != "like" else ""  # похвала — на заметку, правка — в работу (11.11 п. 39)
    _fresh()
    return {"event": ev["id"], **({"message": f"правка {msg}"} if msg else {})}


class AnswerIn(BaseModel):
    question: str
    text: str = ""
    pick: int | None = None  # выбор вставки: номер варианта, -1 — «ни одна» (тогда в text — чего не хватает)


@app.post("/api/videos/{video_id:path}/answers")
@serialized(lambda *args, **kwargs: E.EVENTS_DIR / "question-answers")
def answer_question(video_id: str, body: AnswerIn) -> dict[str, Any]:
    """Ответ пользователя на вопрос Claude по ролику → question.answered в Базе + строка в паспорте ролика."""
    _fresh()
    q = next((q for q in E.find("question.asked", video_id) if q["id"] == body.question), None)
    if not q:
        raise HTTPException(404, "нет такого вопроса")
    prior = next((e for e in E.find("question.answered", video_id) if e["data"]["question"] == body.question), None)
    if prior:
        raise HTTPException(409, "На этот вопрос уже ответили")
    opts = q["data"].get("options", [])
    if body.pick is not None and not (body.pick == -1 or 0 <= body.pick < len(opts)):
        raise HTTPException(400, "нет такого варианта")
    picked = opts[body.pick].get("label", f"вариант {body.pick + 1}") if body.pick is not None and body.pick >= 0 else None
    text = body.text.strip() or (f"выбрала: {picked}" if picked else "")
    if not text:
        raise HTTPException(400, "нужен текст ответа")
    data = {"question": body.question, "text": text, **({"pick": body.pick} if body.pick is not None else {})}
    ev = E.emit("question.answered", video_id, data, actor="user", source="Студия: ответ на вопрос Claude")
    at = q["data"].get("at")
    _passport_note(video_id, f"ответ на вопрос Claude: {text}", f"{int(at // 60)}:{int(at % 60):02d}" if at is not None else "")
    slot = q["data"].get("slot")
    if body.pick is not None and body.pick >= 0 and slot is not None:  # выбор вставки — пересборка скриптом
        media = {k: v for k, v in opts[body.pick].items() if k not in ("why", "url")}
        msg = _auto_rebuild(video_id, {"inserts": {slot: {"media": [media]}}}, ev["id"], f"вставка: {picked}")
        _fresh()
        return {"event": ev["id"], "message": msg}
    try:  # 12.11: ответ уже в Базе — сбой заказа не должен давать 500 (иначе она видит «ничего не происходит»)
        msg = _to_work(video_id, "answer", (ev["id"],))
    except Exception as e:  # noqa: BLE001
        msg = f"записан, но в работу не ушёл: {e}"
    _fresh()
    return {"event": ev["id"], "message": f"ответ {msg}"}


def _to_work(video_id: str, kind: str, include: tuple[str, ...] = ()) -> str:
    """11.11 п. 39: каждое нажатие уходит в работу. Нет заказа — новый заказ со всеми новыми правками и ответами;
    ролик в работе — ляжет в следующий, который откроется сам, когда текущий закончат (work.update → done)."""
    items = list(dict.fromkeys([*_unsent(video_id), *include]))
    if W.request_if_idle(video_id, "rework" if kind == "answer" else kind, items) is None:
        return "добавлен к открытому заказу по этому ролику"
    return "отдан в работу"


class WorkIn(BaseModel):
    note: str = ""


@app.post("/api/videos/{video_id:path}/work")
def give_work(video_id: str, body: WorkIn) -> dict[str, Any]:
    """«Отдать в работу»: все новые правки и ответы по ролику одним заказом → work.requested; сторож чата будит Claude."""
    _fresh()
    if not _rows("SELECT id FROM videos WHERE id = ?", video_id):
        raise HTTPException(404, f"нет ролика {video_id}")
    items = _unsent(video_id)
    if not items and not body.note.strip():
        raise HTTPException(400, "нет новых правок: напишите правку или ответьте на вопрос")
    ev = W.request_if_idle(video_id, "rework", items, body.note.strip())
    if ev is None:
        raise HTTPException(409, "ролик уже в работе — новые правки уйдут следующим заказом")
    return {"event": ev["id"], "work": W.status(video_id)}


# ---------- загрузка исходников из Студии (studio-work-v0.1, шаг 6) ----------
UPLOAD_EXT = {".mov", ".mp4", ".m4v", ".heic", ".jpg", ".jpeg", ".png", ".m4a", ".wav", ".mp3"}
VIDEO_UP = {".mov", ".mp4", ".m4v"}


def _batch_dir(project: str, batch: str) -> Path:
    from .paths import PROJECTS
    p = project.removeprefix("project:")
    if not p or "/" in p or not (PROJECTS / p).is_dir():
        raise HTTPException(404, f"нет проекта {project}")
    if not batch or "/" in batch or batch.startswith("."):
        raise HTTPException(400, "плохое имя партии")
    return PROJECTS / p / "media" / batch


@app.post("/api/upload")
async def upload(request: Request, project: str, name: str, batch: str = "", recipe: str = "") -> dict[str, Any]:
    """Файл исходника потоком (тело запроса = файл) → projects/<п>/media/<партия>/<имя>; партия по умолчанию «ГГГГ-ММ-ДД-исходники».
    Оригиналы в проекте — правило 5.11 («ты можешь перемещать сам оригиналы»); вне git."""
    recipe_context = None
    if recipe:
        from . import daily_recipe as DR
        try:
            recipe_context = DR.context(recipe)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        batch = batch or recipe.replace(":", "-реф-")
    batch = batch or f"{datetime.now():%Y-%m-%d}-исходники"
    folder = _batch_dir(project, batch)
    context_path = folder / "recipe-context.json"
    safe = Path(name).name
    if Path(safe).suffix.lower() not in UPLOAD_EXT:
        raise HTTPException(400, f"этот тип файла не принимаю: {safe}")
    folder.mkdir(parents=True, exist_ok=True)
    dst = folder / safe
    size = 0
    # Поток пишет в свой временный файл. Замок нужен только при фиксации партии.
    import tempfile
    fd, name = tempfile.mkstemp(dir=folder, prefix=f".{safe}-", suffix=".part")
    tmp = Path(name)
    try:
        with os.fdopen(fd, "wb") as handle:
            async for chunk in request.stream():
                await run_in_threadpool(handle.write, chunk)
                size += len(chunk)
        await run_in_threadpool(_commit_upload, tmp, dst, context_path, recipe_context)
    finally:
        tmp.unlink(missing_ok=True)
    return {"batch": batch, "file": safe, "size": size}


def _commit_upload(tmp: Path, dst: Path, context: Path, recipe: dict[str, Any] | None) -> None:
    with file_lock(context):
        if recipe:
            try:
                old = json.loads(context.read_text())
            except FileNotFoundError:
                atomic_text(context, json.dumps(recipe, ensure_ascii=False, indent=2) + "\n")
            else:
                if old["id"] != recipe["id"]:
                    raise HTTPException(409, "эта партия уже относится к другой теме")
        tmp.replace(dst)


def _probe_seconds(f: Path) -> float:
    try:
        stat = f.stat()
        return _probe_cached(f, stat.st_mtime_ns, stat.st_size)
    except (OSError, ValueError, subprocess.SubprocessError):
        return 0.0


@lru_cache(maxsize=256)
def _probe_cached(f: Path, mtime_ns: int, size: int) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True, timeout=20, check=True)
    return float(r.stdout.strip())


def _avg_job(step: str) -> float | None:
    done = [e["data"]["seconds"] for e in E.find("job.finished") if e["data"].get("step") == step and e["data"].get("seconds")]
    return sum(done) / len(done) if len(done) >= 3 else None


@app.get("/api/uploads")
async def uploads_route(project: str) -> dict[str, Any]:
    return await to_thread.run_sync(uploads, project, limiter=_MEDIA_LIMITER)


def uploads(project: str) -> dict[str, Any]:
    """Партии исходников проекта: файлы, длительность, шаги разбора (очередь/идёт/готово) и к какому времени всё будет готово."""
    from datetime import timedelta
    from .paths import PROJECTS
    root = PROJECTS / project.removeprefix("project:") / "media"
    jobs = E.find(("job.started", "job.finished", "job.failed"))
    state: dict[str, dict[str, Any]] = {}
    for e in jobs:  # последнее состояние задачи по её первому аргументу (файл или папка)
        args = e["data"].get("args") or []
        key = args[0] if args else ""
        if e["type"] == "job.started":
            state[e["subject"]] = {"step": e["data"]["step"], "key": key, "state": "идёт", "time": e["time"]}
        elif e["subject"] in state:
            state[e["subject"]].update(state="готово" if e["type"] == "job.finished" else "ошибка", seconds=e["data"].get("seconds"))
    from . import queue
    waiting = queue.waiting()
    batches = []
    for d in sorted((p for p in root.glob("*") if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)[:6] if root.is_dir() else []:
        files = sorted(f for f in d.iterdir() if f.suffix.lower() in UPLOAD_EXT)
        rows, left = [], 0.0
        for f in files:
            sec = _probe_seconds(f) if f.suffix.lower() in VIDEO_UP else 0.0
            words = f.with_name(f.stem + "-words.json")
            run = next((j for j in reversed(list(state.values())) if j["key"] == str(f) and j["step"] == "transcribe"), None)
            queued = any(w["step"] == "transcribe" and w["args"] and w["args"][0] == str(f) for w in waiting)
            st = "готово" if words.exists() else run["state"] if run else "в очереди" if queued else "не начат"
            if st in ("в очереди", "идёт") and sec:
                left += _avg_job("transcribe") or max(10.0, 0.6 * sec)  # GigaAM на CPU ≈ 0,6 длины клипа, пока нет истории
            text = ""
            if words.exists():
                text = " ".join(w.get("text", "") for w in json.loads(words.read_text())[:18]).strip()
            rows.append({"name": f.name, "size": f.stat().st_size, "seconds": round(sec, 1), "state": st, "text": text,
                         "url": None})
        foot = next((j for j in reversed(list(state.values())) if j["key"] == str(d) and j["step"] == "footage"), None)
        foot_queued = any(w["step"] == "footage" and w["args"] and w["args"][0] == str(d) for w in waiting)
        if foot_queued or (foot and foot["state"] == "идёт"):
            left += _avg_job("footage") or 10 + 3 * len(files)
        eta = (datetime.now().astimezone() + timedelta(seconds=left)).isoformat(timespec="seconds") if left else None
        batches.append({"batch": d.name, "files": rows, "footage": foot["state"] if foot else ("в очереди" if foot_queued else "не начат"),
                        "eta": eta, "left_min": round(left / 60, 1)})
    return {"project": project, "batches": batches}


class ProcessIn(BaseModel):
    project: str
    batch: str


@app.post("/api/uploads/process")
def process_batch(body: ProcessIn) -> dict[str, Any]:
    """«Разобрать»: разбор файлов (метаданные, дубли, листы) + расшифровка каждого видео в очередь; заказ Claude (work.requested
    kind sources) — предложить, какие ролики и в каком формате/стиле из этих исходников (решает пользователь)."""
    folder = _batch_dir(body.project, body.batch)
    if not folder.is_dir():
        raise HTTPException(404, "нет такой партии")
    p = body.project.removeprefix("project:")
    tasks = [_queue("footage", [str(folder), "--project", p])["task"]]
    vids = sorted(f for f in folder.iterdir() if f.suffix.lower() in VIDEO_UP)
    for f in vids:
        if not f.with_name(f.stem + "-words.json").exists():
            tasks.append(_queue("transcribe", [str(f), str(f.with_name(f.stem + "-words.json"))])["task"])
    note = f"партия {body.batch}"
    context_path = folder / "recipe-context.json"
    if context_path.is_file():
        context = json.loads(context_path.read_text())
        note += f"; Рецепт дня: {context['topic']}; реф {context['reference']}; приём: {context['mechanism']}. Сохранить выбранную тему при монтаже."
    ev = W.request(f"project:{p}", "sources", [f.name for f in vids], note)
    return {"tasks": len(tasks), "work": ev["id"]}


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
    fonts = _our_font_files()
    refs = _rows("SELECT r.*, (SELECT count(*) FROM shots s WHERE s.ref = r.id) AS shots FROM refs r ORDER BY r.author")
    for r in refs:
        r["frames"] = _keyframes([r["id"]], 6)
    return {"inserts": [{"category": k, "items": v} for k, v in sorted(inserts.items())],
            "fonts": [{"name": f.stem.removesuffix(" 2"), "family": f"f{i}", "url": f"/files/fonts/{f.relative_to(FONTS)}"} for i, f in enumerate(fonts)],
            "refs": refs, "persona": sum(1 for _ in (LIBRARY / "persona").rglob("*") if _.is_file() and _.name != ".DS_Store")}


def _our_font_files() -> list[Path]:
    """Наши шрифты (library/fonts): один шрифт лежит в нескольких форматах и копиях « 2» — по одному, в лучшем формате."""
    best: dict[str, Path] = {}
    for f in sorted(FONTS.rglob("*"), key=lambda f: FONT_EXT.index(f.suffix.lower()) if f.suffix.lower() in FONT_EXT else 9):
        if f.suffix.lower() in FONT_EXT:
            best.setdefault(f.stem.removesuffix(" 2").lower(), f)
    return sorted(best.values(), key=lambda f: f.name.lower())


def _has_cyrillic(font: Path) -> bool:
    try:
        from PIL import ImageFont
        f = ImageFont.truetype(str(font), 40)
        return all(f.getmask(ch).getbbox() is not None for ch in "ЖЩЫЮя") and f.getmask("Ж").getbbox() != f.getmask("\uffff").getbbox()
    except Exception:  # noqa: BLE001 — сломанный файл шрифта: не показываем как годный
        return False


# Google Fonts с кириллицей — кандидаты под жирные подписи (как SF/Inter у Тенфолда); утверждает пользователь (rules/README 5.11)
GOOGLE_FONTS = ["Inter Tight", "Onest", "Golos Text", "Manrope", "Unbounded", "Montserrat", "Rubik", "Nunito Sans"]


@app.get("/api/fonts")
def fonts_for_pick() -> list[dict[str, Any]]:
    """Шрифты для выбора к ролику: наши (с проверкой кириллицы) и кандидаты Google Fonts с кириллицей."""
    ours = [{"name": f.stem.removesuffix(" 2"), "family": f"our{i}", "url": f"/files/fonts/{f.relative_to(FONTS)}", "source": "наш",
             "cyrillic": _has_cyrillic(f)} for i, f in enumerate(_our_font_files()) if f.suffix.lower() in (".ttf", ".otf")]
    google = [{"name": n, "family": n, "url": None, "source": "Google", "cyrillic": True} for n in GOOGLE_FONTS]
    return [f for f in ours if f["cyrillic"]] + google


class FontIn(BaseModel):
    font: str
    source: str = ""


@app.post("/api/videos/{video_id:path}/font")
def choose_font(video_id: str, body: FontIn) -> dict[str, Any]:
    """Пользователь выбрал шрифт ролика → decision.recorded (kind font) в Базе + строка в паспорте; план ролика берёт его отсюда."""
    _fresh()
    if not _rows("SELECT id FROM videos WHERE id = ?", video_id):
        raise HTTPException(404, f"нет ролика {video_id}")
    ev = E.emit("decision.recorded", video_id, {"topic": "шрифт ролика", "quote": f"шрифт: {body.font}", "kind": "font",
                                                "font": body.font, "font_source": body.source}, actor="user", source="Студия: выбор шрифта")
    _passport_note(video_id, f"шрифт ролика: {body.font} ({body.source})", "")
    msg = _auto_rebuild(video_id, {"font": body.font}, ev["id"], f"шрифт {body.font}") if body.source == "Google" \
        else "выбор записан; наш шрифт подключит Claude"
    _fresh()
    return {"event": ev["id"], "message": msg}


VIDEO_MARKS = {"best": "лучший", "good": "хороший", "ok": "нормальный", "redo": "перемонтировать", "meh": "стрёмно", "drop": "не берём"}


class VideoMarkIn(BaseModel):
    mark: str


@app.post("/api/videos/{video_id:path}/mark")
def video_mark(video_id: str, body: VideoMarkIn) -> dict[str, Any]:
    """Её оценка ролика цветом (лучший / хороший / нормальный / перемонтировать / не берём) → decision.recorded (kind mark).
    Читает Claude: tools/factory video marks. Последняя отметка действует."""
    _fresh()
    if not _rows("SELECT id FROM videos WHERE id = ?", video_id):
        raise HTTPException(404, f"нет ролика {video_id}")
    if body.mark not in VIDEO_MARKS:
        raise HTTPException(400, "отметка: " + " / ".join(VIDEO_MARKS))
    ev = E.emit("decision.recorded", video_id, {"topic": "оценка ролика", "quote": f"отметка: {VIDEO_MARKS[body.mark]}", "kind": "mark",
                                                "mark": body.mark}, actor="user", source="Студия: отметка ролика")
    sent = _deliver_on_mark(video_id) if body.mark in ("best", "good", "ok") else None  # 19.11: только в ЧИСТОВЫЕ; iCloud — лишь по её просьбе
    # 25.11 её «исправь в коде»: «Перемонтировать» сразу открывает заказ, не нужно нажимать «Отдать в работу»
    if body.mark == "redo":
        _to_work(video_id, "rework")
    return {"event": ev["id"], "mark": body.mark, "sent": sent}


def _deliver_on_mark(video_id: str) -> str | None:
    """19.11 её слова: «если я пишу ролик нормальный, значит… скинуть мне уже хорошую версию, отрендеренную, чтобы я могла отправить».
    Последняя версия ролика (полное качество) → «Ролики/ЧИСТОВЫЕ» и iCloud «Монтаж-обмен/для-телефона»; событие в Базу."""
    import shutil
    from .paths import RENDERS
    last = next((e for e in reversed(E.find("video.version_rendered", video_id)) if (e.get("data") or {}).get("path")), None)
    src = Path(last["data"]["path"]).expanduser() if last else None
    if not src or not src.is_file():
        return None
    # 21.11: не копировать сборку ниже 1080px как чистовик — ETOT_DRAFT даёт 540×960 ~0,3 Мбит/с
    # 22.11: также проверять битрейт — crf=20 без --video-bitrate даёт ~5 Мбит/с, нужно ≥9
    try:
        import json as _json_probe
        _probe_j = _json_probe.loads(subprocess.run(
            ["ffprobe", "-v", "quiet", "-select_streams", "v:0",
             "-show_entries", "stream=width:format=bit_rate",
             "-of", "json", str(src)],
            capture_output=True, text=True, timeout=15,
        ).stdout)
        width = int(_probe_j["streams"][0].get("width", 0)) if _probe_j.get("streams") else 0
        bit_rate = int(_probe_j.get("format", {}).get("bit_rate", 0)) if _probe_j.get("format") else 0
    except (ValueError, subprocess.TimeoutExpired, OSError, KeyError, IndexError):
        width, bit_rate = 0, 0
    if 0 < width < 1080:
        return None  # черновик 540p — не чистовик; пересобрать без ETOT_DRAFT, затем отметить снова
    if 0 < bit_rate < 9_000_000:
        return None  # низкий битрейт (< 9 Мбит/с) — не чистовик; пересобрать через tools/final_render.py
    name = f"{video_id.split('/')[-1]}-{str(last['data'].get('version', '')).split(' ')[0] or 'final'}.mp4"
    try:
        (RENDERS / "ЧИСТОВЫЕ").mkdir(exist_ok=True)
        shutil.copy2(src, RENDERS / "ЧИСТОВЫЕ" / name)
    except OSError:
        return None
    E.emit("decision.recorded", video_id, {"topic": "выдача", "quote": f"готовый файл в ЧИСТОВЫЕ: {name}", "kind": "delivered", "file": name},
           actor="claude", source="Студия: отметка → выдача")
    # 21.11 её решение: «после одобренных черновики пусть удаляются» — только файлы этого ролика в ЧЕРНОВИКИ, чистовик уже скопирован
    drafts_dir = (RENDERS / "ЧЕРНОВИКИ").resolve()
    for ev in E.find("video.version_rendered", video_id):
        p = Path(str((ev.get("data") or {}).get("path", ""))).expanduser()
        try:
            if p.suffix == ".mp4" and p.is_file() and drafts_dir in p.resolve().parents:
                p.unlink()
        except OSError:
            pass
    # 19.11 её слова: «реклама ушла из "мне"… его вообще нигде нет» — «Готовые» показывают только чистовую версию
    E.emit("video.version_rendered", video_id, {"version": str(last["data"].get("version", "")), "path": str(RENDERS / "ЧИСТОВЫЕ" / name),
           "kind": "final", "plan_path": str(last["data"].get("plan_path", "")), "note": "чистовая по её отметке"}, actor="claude", source="Студия: отметка → Готовые")
    return name


class VideoHideIn(BaseModel):
    hidden: bool


@app.post("/api/videos/{video_id:path}/hide")
def video_hide(video_id: str, body: VideoHideIn) -> dict[str, Any]:
    """«Убрать» / «Вернуть» ролик в списках Студии (её слова 11.11: «дать кнопку удалить, чтобы я могла их из интерфейса удалять»).
    В Базе и на диске ничего не удаляется: это отметка decision.recorded (kind hidden), последняя действует."""
    _fresh()
    if not _rows("SELECT id FROM videos WHERE id = ?", video_id):
        raise HTTPException(404, f"нет ролика {video_id}")
    ev = E.emit("decision.recorded", video_id, {"topic": "ролик в списках Студии", "quote": "убрать из списков" if body.hidden else "вернуть в списки",
                                                "kind": "hidden", "hidden": body.hidden}, actor="user", source="Студия: убрать ролик")
    return {"event": ev["id"], "hidden": body.hidden}


@app.on_event("startup")
def _autopilot_start() -> None:
    import threading
    from . import autopilot
    threading.Thread(target=autopilot.run_forever, daemon=True, name="autopilot").start()


@app.get("/api/codex-queue")
def codex_queue():
    running = []
    queued = 0
    recent = []
    for path in sorted((KNOWLEDGE / "queue").glob("*.md")):
        try:
            with path.open(encoding="utf-8") as job:
                text = job.read()
                updated = os.fstat(job.fileno()).st_mtime
        except FileNotFoundError:
            continue
        if not text.startswith("---\n"):
            continue
        header, separator, _ = text.partition("\n---\n")
        if not separator:
            continue
        meta = {
            key.strip(): value.strip()
            for line in header.splitlines()[1:] if ":" in line
            for key, value in [line.split(":", 1)]
        }
        status = meta.get("status")
        if status == "new":
            queued += 1
        elif status == "running":
            running.append({"name": path.stem, "started": meta.get("started")})
        elif status in {"done", "failed"}:
            # Старые и текущие задания содержат exit, но без отметки завершения.
            recent.append((updated, {
                "name": path.stem,
                "status": status,
                "finished": datetime.fromtimestamp(updated).isoformat(timespec="seconds"),
                "exit": meta.get("exit"),
            }))
    recent.sort(key=lambda item: item[0], reverse=True)
    return {"running": running, "queued": queued, "recent": [job for _, job in recent[:3]]}


def _me_waiting(inserts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from . import autopilot
    _seen = autopilot._load(autopilot.SEEN)
    # 24.11 «в Мне каша»: скрытое («Посмотрела»/чистка) не показываем; отчёты Выкладчика — не вопросы ей, они в Telegram-сводке
    questions = [q for q in _questions() if q["answer"] is None and q["id"] not in _seen and not q["subject"].startswith("video:выкладка/")]
    titles = {e["subject"]: e["data"].get("title") for e in E.find("video.created")}
    carousel_links = {}
    for png in _carousel_dirs() if questions else []:
        folder = png.parent
        project = folder.parents[1].name
        number = folder.name.split("-")[0]
        cid = f"carousel:{project}/{folder.name}"
        link = (titles.get(f"video:{project}/carousel-{number}") or "Карусель", f"/carousels#{cid}")
        carousel_links[cid] = carousel_links[f"video:{project}/carousel-{number}"] = link
    tasks = list(inserts)
    for q in questions:
        subject = q["subject"]
        title, link = carousel_links.get(subject, (titles.get(subject), f"/video/{quote(subject, safe='')}"))
        tasks.append({**q, "key": q["id"], "video": title, "title": q["text"], "link": link, "kind": "answer"})
    for f in findings_get()["items"]:
        if f["waiting_for_answer"]:
            page = f.get("page", "plan")
            tasks.append({"kind": "finding", "key": f["id"], "video": f["title"], "title": f["ask"],
                          "link": f"/{page}#finding-{f['id']}", "time": f["date"]})
    for t in plan()["tasks"]:
        if t["status"] == "wait":
            tasks.append({"kind": "plan", "key": t["id"], "video": t["title"], "title": t.get("ask") or "",
                          "link": f"/board#{t['id']}", "time": t.get("said", "")})
    tasks = _recent_waiting(tasks)
    for post in _telegram_data(TG_WARM_FILE)["posts"]:
        if post["status"] == "draft":
            tasks.append({"kind": "finding", "key": post["id"], "video": post["title"],
                          "title": "Ок для канала?", "link": f"/telegram?post={post['id']}", "time": post["date"]})
    return tasks


WAIT_DAYS = 3  # её слова 21.11: старое (Пусан, Тенфолд…) в «Ждёт ответа» не нужно; вопросы остаются в Базе


def _recent_waiting(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Только вопросы за последние WAIT_DAYS дней; без даты — оставляем."""
    edge = (datetime.now() - timedelta(days=WAIT_DAYS)).strftime("%Y-%m-%d")
    return [t for t in tasks if not t.get("time") or str(t["time"])[:10] >= edge]


@app.get("/api/me/waiting")
async def me_waiting() -> dict[str, Any]:
    """Счётчик и вопросы доступны до загрузки допусков готовых каруселей."""
    def _waiting() -> dict[str, Any]:
        from . import autopilot
        tasks = _me_waiting([t for t in autopilot.for_you() if t["kind"] == "inserts"])
        return {"waiting": len(tasks), "tasks": tasks}
    return await to_thread.run_sync(_waiting, limiter=_FAST_LIMITER)


@app.get("/api/me")
async def me_route() -> dict[str, Any]:
    return await to_thread.run_sync(me_tasks, limiter=_FAST_LIMITER)


_CAR_CACHE: dict[str, Any] = {"t": 0.0, "v": []}


def _carousels_cached() -> list[dict[str, Any]]:
    """22.11: carousels() идёт ~31 с, «Мне» падала по таймауту 30 с. Кэш 5 мин, обновление в фоне."""
    import threading
    import time as _t
    c = _CAR_CACHE
    if _t.time() - c["t"] > 300 and not c.get("busy"):
        c["busy"] = True
        def _fill() -> None:
            try:
                c["v"], c["t"] = carousels(), _t.time()
            finally:
                c["busy"] = False
        threading.Thread(target=_fill, daemon=True).start()
    return c["v"]


def me_tasks() -> dict[str, Any]:
    """Готовое к просмотру и вопросы, на которые ещё нужен ответ."""
    from . import autopilot

    incoming = autopilot.for_you()
    waiting = _me_waiting([t for t in incoming if t["kind"] == "inserts"])
    tasks = [t for t in incoming if t["kind"] == "watch"]
    seen = autopilot._load(autopilot.SEEN)
    for c in _carousels_cached():
        r = c["review"]
        key = f"{c['id']}@{r.get('revision', '')[:12]}"
        if (r.get("allowed") and not c["published"] and c.get("editorial_decision") not in ("accepted", "taken_in_work")
                and not str(r.get("verdict", "")).startswith("Принята") and key not in seen
                and all(q["answer"] is not None for q in c["questions"])
                and not any(n["status"] in ("waiting", "working") for n in c["notes"])):
            tasks.append({"kind": "watch", "key": key, "video": c["title"], "title": "Карусель",
                          "link": f"/carousels#{c['id']}", "time": ""})
    # 24.11: свежий чистовик/переделка после её последней отметки — наверх «Готово смотреть», с понятным названием
    have = {t.get("key") for t in tasks}
    from datetime import datetime as _dt, timedelta as _td
    _two_days_ago = (_dt.now().astimezone() - _td(days=2)).isoformat(timespec="seconds")
    for ev in reversed(E.find("video.version_rendered")):
        vid = ev["subject"]
        # 24.11: и черновики последних 2 суток (сегодняшняя съёмка 11–14 не была видна в «Мне»)
        if ev["data"].get("kind") not in ("final", "draft") or vid in have or ev["time"] <= seen.get(vid, "") or ev["time"] < _two_days_ago:
            continue
        marks = [e for e in E.find("decision.recorded", vid) if e["data"].get("kind") == "mark"]
        if marks and marks[-1]["time"] > ev["time"]:
            continue
        if ev["data"].get("kind") == "final" and marks and marks[-1]["data"].get("mark") in ("best", "good", "ok"):
            continue  # 24.11 её «зачем одобренные снова в Мне?»: чистовик после одобрения — не новый ролик для просмотра
        # 25.11 её «исправь в коде»: черновик, не прошедший Проверяющего/Критика — не показывать, перемонтаж идёт сам
        if ev["data"].get("kind") == "draft" and not autopilot.judged_ok(vid, ev["data"].get("version", ""), ev["time"]):
            continue
        have.add(vid)
        title = next((e["data"].get("title") for e in E.find("video.created", vid)), None) or vid.split("/")[-1]
        tasks.insert(len([t for t in tasks if t.get("title", "").startswith("Ролик готов")]), {"kind": "watch", "key": vid, "video": title, "title": "Ролик готов — посмотри и отметь",
                         "link": f"/video/{quote(vid, safe='')}", "time": ev["time"]})
    # 24.11: свежие исследования «для неё» — показываем в «Мне» пока не нажала «Посмотрела» (key: research:<stem>)
    _three_days_ago = (_dt.now().astimezone() - _td(days=3)).astimezone()
    for rf in sorted((KNOWLEDGE / "research").glob("*.md"), key=lambda f: f.stat().st_mtime, reverse=True)[:20]:
        if _dt.fromtimestamp(rf.stat().st_mtime).astimezone() < _three_days_ago:
            break
        peek = rf.read_text(encoding="utf-8", errors="ignore")
        first_h = next((l.lstrip("# ").strip() for l in peek.splitlines() if l.startswith("#")), rf.stem)
        low = (rf.name + " " + first_h).lower()
        for_her = any(k in low for k in RESEARCH_FOR_HER) and not any(k in low for k in RESEARCH_INNER)
        if not for_her:
            continue
        rkey = f"research:{rf.stem}"
        if rkey in seen or rkey in have:
            continue
        rtitle = first_h
        have.add(rkey)
        tasks.append({"kind": "watch", "key": rkey, "video": rtitle, "title": "Исследование → прочитай",
                      "link": f"/research#{quote(rf.name, safe='')}", "time": mtime_iso(rf)})
    # 25.11: карточка «Аналитика за неделю» — показываем в «Мне», пока не нажала «Посмотрела» (key: analytics:<end>)
    analytics_dir = KNOWLEDGE / "analytics"
    if analytics_dir.is_dir():
        for af in sorted(analytics_dir.glob("*.json"), reverse=True)[:2]:
            akey = f"analytics:{af.stem}"
            if akey not in seen and akey not in have:
                try:
                    adata = json.loads(af.read_text(encoding="utf-8"))
                    start_a, end_a = adata.get("start", ""), adata.get("end", "")
                    if start_a and end_a:
                        label = f"{start_a[8:10]}.{start_a[5:7]} — {end_a[8:10]}.{end_a[5:7]}"
                        have.add(akey)
                        tasks.append({"kind": "watch", "key": akey, "video": f"Аналитика {label}",
                                      "title": "Недельная аналитика готова", "link": "/analytics",
                                      "time": mtime_iso(af)})
                except (json.JSONDecodeError, OSError, KeyError):
                    pass
    themes_key = f"carousel-themes:{CAROUSEL_THEMES.name}"
    if CAROUSEL_THEMES.is_file() and themes_key not in seen:
        tasks.append({"kind": "watch", "key": themes_key, "video": "10 тем каруселей из записей Даши",
                      "title": "Темы каруселей — посмотри",
                      "link": f"/research#{CAROUSEL_THEMES.name}", "time": mtime_iso(CAROUSEL_THEMES)})
    vk_summary = VK_GROUP / "SUMMARY.md"
    if vk_summary.is_file() and "vk-group:411" not in seen:
        tasks.append({"kind": "watch", "key": "vk-group:411", "video": "Переупаковка группы ВК",
                      "title": "ВК: выбери название и оформление",
                      "link": "/research#vk-group-summary.md", "time": mtime_iso(vk_summary)})
    vk_v2 = VK_GROUP / "assets" / "v2" / "_board.png"
    if vk_v2.is_file() and "vk-group:v2" not in seen:
        tasks.append({"kind": "watch", "key": "vk-group:v2", "video": "Оформление ВК по рефу Neurofam",
                      "title": "ВК v2: посмотри обложку, меню, услуги, закреп",
                      "link": "/files/vk-group/v2/_board.png", "time": mtime_iso(vk_v2)})
    done = [t for t in autopilot.seen_recent() if t["what"] != "вопрос"]
    return {"count": len(tasks) + len(waiting), "waiting": len(waiting), "tasks": tasks + waiting, "done": done}


class SeenIn(BaseModel):
    key: str


@app.post("/api/me/seen")
def me_seen(body: SeenIn) -> dict[str, Any]:
    from . import autopilot
    autopilot.mark_seen(body.key)
    return {"ok": True}


PLAN_FILE = KNOWLEDGE / "plan.json"
PLAN_STATUSES = ("queue", "work", "wait", "done", "later", "dropped")


@app.get("/api/plan")
def plan() -> dict[str, Any]:
    """Страница «План» (её решение 11.11): ключевая задача, итоги дней, её задачи со статусами, цели. Источник knowledge/plan.json."""
    data = json.loads(PLAN_FILE.read_text())
    data.setdefault("columns", PLAN_COLUMNS)
    # 16.11 (ревизия Г4): карточки, записанные именем колонки или старым статусом, были не видны на доске — читаем оба написания
    names = {c["name"]: c["id"] for c in data["columns"]} | {"ideas": "idea"}
    olds = {"todo": "queue", "doing": "work", "idea": "queue", "review": "wait", "in_progress": "work",
            "в работе": "work", "ждёт тебя": "wait", "ждёт": "queue"}
    names["Идеи"] = "idea"
    replies = {e["data"]["task"]: e["id"] for e in E.find("feedback.said") if e["data"].get("task")}
    owners = _reply_work(set(replies.values()))
    for t in data.get("tasks", []):
        t["board"] = names.get(t.get("board"), t.get("board") or "later")
        t["status"] = olds.get(t.get("status"), t.get("status"))
        t["reply_status"] = owners.get(replies.get(t["id"]))
    return data


class PlanStatusIn(BaseModel):
    status: str
    closed_where: str = ""


@app.post("/api/plan/task/{task_id}")
@serialized(lambda *args, **kwargs: PLAN_FILE)
def plan_task(task_id: str, body: PlanStatusIn) -> dict[str, Any]:
    """Она меняет статус задачи кнопкой: файл плана + событие в Базе (решение не теряется)."""
    if body.status not in PLAN_STATUSES:
        raise HTTPException(400, f"статус один из: {', '.join(PLAN_STATUSES)}")
    data = json.loads(PLAN_FILE.read_text())
    task = next((t for t in data["tasks"] if t["id"] == task_id), None)
    if not task:
        raise HTTPException(404, f"нет задачи {task_id}")
    task["status"] = body.status
    if body.status == "done" and not task.get("done_at"):
        task["done_at"] = datetime.now().date().isoformat()  # 17.11: день, когда сделано — для недели на «Плане»
    where = body.closed_where.strip()
    if body.status == "done" and where:
        task["closed_where"] = where
    atomic_text(PLAN_FILE, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    event_quote = f"{task['title']}: {body.status}" + (f" — {where}" if where else "")
    E.emit("decision.recorded", "ws:factory", {"topic": "статус задачи в плане", "quote": event_quote, "kind": "plan"},
           actor="user", source="studio:plan")
    return {"ok": True}


class WeekIn(BaseModel):
    kind: str  # reached | you | key | summary
    key: str   # дата дня (reached/you/key) или понедельник недели (summary)
    value: Any = None


@app.post("/api/plan/week")
@serialized(lambda *args, **kwargs: PLAN_FILE)
def plan_week(body: WeekIn) -> dict[str, Any]:
    """Вид «Неделя» на «Плане»: отметка «достигнута», что сделала она, ключевая задача дня, итог недели. Хранится в plan.json → week."""
    if body.kind not in ("reached", "you", "key", "summary"):
        raise HTTPException(400, "kind: reached, you, key или summary")
    data = json.loads(PLAN_FILE.read_text())
    w = data.setdefault("week", {"marks": {}, "summary": {}})
    if body.kind == "summary":
        w.setdefault("summary", {})[body.key] = str(body.value or "")
    else:
        w.setdefault("marks", {}).setdefault(body.key, {})[body.kind] = body.value
    atomic_text(PLAN_FILE, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return {"ok": True}


# ---------- Уникализация (её ответ 16.11: «отдельная вкладка слева "уникализация" и прогоним там любой ролик "хорошо"/"отлично"») ----------
# ── Креативный директор: чат на странице Instagram (её решение 17.11, проба способа А из research/2026-11-15-claude-в-студии.md):
# Студия сама запускает Claude Code без окна (claude -p) в доме, в её подписку; один разговор продолжается (--resume).
CD_LOG = KNOWLEDGE / "cd_chat.jsonl"
CD_STATE = {"busy": False}


def _cd_msgs() -> list[dict[str, Any]]:
    with file_lock(CD_LOG, flags=fcntl.LOCK_SH):
        return [json.loads(l) for l in CD_LOG.read_text().splitlines() if l.strip()] if CD_LOG.is_file() else []


def _cd_add(m: dict[str, Any]) -> None:
    append_line(CD_LOG, json.dumps(m, ensure_ascii=False) + "\n")


def _cd_run(text: str) -> None:
    import subprocess, threading
    def work() -> None:
        try:
            sid = next((m["session"] for m in reversed(_cd_msgs()) if m.get("session")), None)
            role = (KNOWLEDGE / "roles/creative-director.md").read_text()
            cmd = ["claude", "-p", "--model", "sonnet", "--strict-mcp-config", "--output-format", "json", "--append-system-prompt", role,
                   "--allowedTools", f"Read Grep Glob WebSearch WebFetch Edit(/{KNOWLEDGE}/findings.json) Edit(/{KNOWLEDGE}/plan.json)",
                   "--permission-mode", "dontAsk"] + (["--resume", sid] if sid else [])
            r = subprocess.run(cmd, input=text, capture_output=True, text=True, cwd=str(KNOWLEDGE.parent), timeout=900)
            d = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
            _cd_add({"who": "cd", "text": d.get("result") or ("Ошибка: " + (r.stderr or r.stdout)[-400:]), "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
                     "session": d.get("session_id") or sid, "cost": d.get("total_cost_usd")})
        except Exception as e:  # noqa: BLE001
            _cd_add({"who": "cd", "text": f"Ошибка запуска: {e}", "time": time.strftime("%Y-%m-%dT%H:%M:%S")})
        finally:
            CD_STATE["busy"] = False
    CD_STATE["busy"] = True
    threading.Thread(target=work, daemon=True).start()


_CD_SEND_LOCK = threading.Lock()


class CdIn(BaseModel):
    text: str
    card: str = ""


@app.get("/api/cd/chat")
def cd_chat_get() -> dict[str, Any]:
    return {"busy": CD_STATE["busy"], "messages": [{k: m.get(k) for k in ("who", "text", "time", "card")} for m in _cd_msgs()][-80:]}


@app.post("/api/cd/chat")
def cd_chat_post(body: CdIn) -> dict[str, Any]:
    t = body.text.strip()
    if not t:
        raise HTTPException(400, "пустое сообщение")
    with _CD_SEND_LOCK:
        if CD_STATE["busy"]:
            raise HTTPException(409, "креативный директор ещё отвечает")
        _cd_add({"who": "me", "text": t, "time": time.strftime("%Y-%m-%dT%H:%M:%S"), **({"card": body.card} if body.card else {})})
        E.emit("decision.recorded", "project:dadaria-reels", {"topic": "чат креативного директора", "quote": t, "kind": "cd_chat", **({"card": body.card} if body.card else {})}, actor="user", source="studio")
        _cd_run((f"[Ответ на вопрос карточки «{body.card}»] " if body.card else "") + t)
    return {"ok": True}


_CAROUSEL_STRUCTURE_LABELS = {"story": "История", "mistake": "Типичная ошибка", "myth": "Миф"}


def _carousel_finding_brief(fid: str) -> Path:
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", fid):
        raise HTTPException(404, "нет карточки карусели")
    return KNOWLEDGE / "carousel-briefs" / fid / "review-brief.json"


def _carousel_finding(item: dict[str, Any]) -> bool:
    if item.get("page") != "carousels":
        return False
    section = item.get("section")
    return section in ("mine", "carousel", "questions") or (
        section is None and "карусел" in item.get("kind", "").lower()
    )


def _read_carousel_finding_brief(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text()) if path.is_file() else {}


class CarouselStructureIn(BaseModel):
    structure: Literal["story", "mistake", "myth"]


@app.post("/api/findings/{fid}/structure")
@serialized(lambda *args, **kwargs: KNOWLEDGE / "findings.json")
def findings_structure(fid: str, body: CarouselStructureIn) -> dict[str, Any]:
    path = _carousel_finding_brief(fid)
    items = json.loads((KNOWLEDGE / "findings.json").read_text())["items"]
    item = next((x for x in items if x["id"] == fid and _carousel_finding(x)), None)
    if item is None:
        raise HTTPException(404, "нет карточки карусели")
    if item.get("approved") or item.get("running") or item.get("result"):
        raise HTTPException(409, "сборка по карточке уже началась")
    brief = _read_carousel_finding_brief(path)
    subject = "project:dadaria-reels"
    topic = "структура карусели"
    previous = next((event for event in reversed(E.find("decision.recorded", subject))
                     if event["data"].get("card") == fid and event["data"].get("topic") == topic), None)
    # Журнал пишется первым. Если снимок не сохранился, повтор запроса восстанавливает его без дубля.
    if previous is None or previous["data"].get("structure") != body.structure:
        previous = E.emit("decision.recorded", subject,
                          {"topic": topic, "quote": _CAROUSEL_STRUCTURE_LABELS[body.structure],
                           "card": fid, "structure": body.structure}, actor="user", source="studio")
    brief.update(structure=body.structure, structure_event=previous["id"])
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_text(path, json.dumps(brief, ensure_ascii=False, indent=2) + "\n")
    return {"ok": True, "structure": body.structure}


def digest_issues(directory: Path) -> list[dict[str, str]]:
    items = []
    for path in sorted(directory.glob("*.md"), reverse=True):
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", path.stem) or path.is_symlink():
            continue
        try:
            date = datetime.strptime(path.stem, "%Y-%m-%d").date()
            body = path.read_text(encoding="utf-8").strip()
        except (ValueError, FileNotFoundError, IsADirectoryError):
            continue
        if body:
            items.append({"date": date.isoformat(), "text": body})
    return items


@app.get("/api/reach")
def reach_get() -> dict[str, Any]:
    """21.11 её просьба: одна главная цифра — охват (показы) за день и за неделю по всем площадкам, цель 1 000 000.
    Источник — cache/reach.json (Metricool brandSummary: показы по каждому посту; обновляет чат с Metricool)."""
    from datetime import datetime, timedelta
    f = Path(__file__).resolve().parents[2] / "cache" / "reach.json"
    if not f.is_file():
        return {"ok": False}
    d = json.loads(f.read_text())
    now = datetime.now()
    def since(days: int) -> list[dict[str, Any]]:
        edge = (now - timedelta(days=days)).strftime("%Y%m%d%H%M%S")
        return [x for x in d.get("posts", []) if x.get("date", "") >= edge]
    def pack(items: list[dict[str, Any]]) -> dict[str, Any]:
        nets: dict[str, dict[str, int]] = {}
        for x in items:
            n = nets.setdefault(x["network"], {"posts": 0, "reach": 0})
            n["posts"] += 1; n["reach"] += int(x.get("impressions") or 0)
        return {"posts": len(items), "reach": sum(v["reach"] for v in nets.values()), "networks": nets}
    return {"ok": True, "pulled": d.get("pulled"), "goal_week": d.get("goal_week", 1000000), "day": pack(since(1)), "week": pack(since(7))}


@app.get("/api/digest")
def digest_get() -> dict[str, Any]:
    """Утренние и еженедельные сводки, от свежих к старым."""
    directory = KNOWLEDGE / "digest"
    return {"items": digest_issues(directory), "weekly": digest_issues(directory / "weekly")}


@app.get("/api/analytics")
def analytics_get() -> dict[str, Any]:
    """Недельная аналитика по всем сетям (25.11). Источник knowledge/analytics/<end>.json, заполняется tools/weekly_analytics.py."""
    directory = KNOWLEDGE / "analytics"
    weeks = []
    if directory.is_dir():
        for f in sorted(directory.glob("*.json"), reverse=True):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                if data.get("start") and data.get("end"):
                    weeks.append(data)
            except (json.JSONDecodeError, OSError):
                pass
    return {"weeks": weeks}


@app.get("/api/findings")
def findings_get() -> dict[str, Any]:
    """Страница «Выводы» (её решение 17.11): итоги исследований и разборов карточками. Источник knowledge/findings.json."""
    f = KNOWLEDGE / "findings.json"
    items = json.loads(f.read_text()).get("items", []) if f.is_file() else []
    feedback = {e["data"]["answer_to"]: e for e in E.find("feedback.said")
                if e["data"].get("answer_to", "").startswith("finding:")}
    owners = _reply_work({e["id"] for e in feedback.values()})
    for item in items:
        if _carousel_finding(item) and re.fullmatch(r"[a-zA-Z0-9_-]+", item["id"]):
            item["structure"] = _read_carousel_finding_brief(_carousel_finding_brief(item["id"])).get("structure")
        answer = feedback.get(f"finding:{item['id']}")
        stored = item.get("answers") or []
        # Ответ относится к конкретной формулировке. Старые ответы без неё читаются как прежде.
        previous_ask = stored[-1].get("ask", item.get("ask")) if stored else None
        if answer:
            previous_ask = answer["data"].get("ask", item.get("ask"))
        item["waiting_for_answer"] = bool(item.get("ask") and previous_ask != item["ask"])
        item["reply_status"] = owners.get(answer["id"]) if answer and not item["waiting_for_answer"] else None
        if answer and (not stored or stored[-1]["text"] != answer["data"]["quote"]):
            item["answers"] = [*stored, {"time": answer["time"], "text": answer["data"]["quote"]}]
    return {"items": items}


@app.get("/api/instagram/shoot")
def instagram_shoot() -> dict[str, Any]:
    """Съёмочные карточки дня: последний knowledge/cd/shoot/*.json."""
    files = sorted((KNOWLEDGE / "cd" / "shoot").glob("*.json")) if (KNOWLEDGE / "cd" / "shoot").is_dir() else []
    return json.loads(files[-1].read_text()) if files else {}


@app.get("/api/instagram/recipe")
def instagram_recipe() -> dict[str, Any]:
    from . import daily_recipe as DR
    try:
        return DR.get()
    except ValueError as e:
        raise HTTPException(409, str(e)) from e


class RecipeFilmedIn(BaseModel):
    topic: int


@app.post("/api/instagram/recipe/{item_id}/filmed")
def instagram_recipe_filmed(item_id: str, body: RecipeFilmedIn) -> dict[str, Any]:
    from . import daily_recipe as DR
    try:
        return DR.select(item_id, body.topic)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


class RecipeCommentIn(BaseModel):
    text: str


@app.post("/api/instagram/recipe/{item_id}/comment")
def instagram_recipe_comment(item_id: str, body: RecipeCommentIn) -> dict[str, Any]:
    from . import daily_recipe as DR
    try:
        row = DR.comment(item_id, body.text)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    _save_answer("recipe", item_id, "комментарий к рефу дня", body.text)
    return row


@app.get("/api/instagram/recipe/{item_id}/context")
def instagram_recipe_context(item_id: str) -> dict[str, Any]:
    from . import daily_recipe as DR
    try:
        return DR.context(item_id)
    except ValueError as e:
        raise HTTPException(404, str(e)) from e


class AnswerIn(BaseModel):
    text: str


def _save_answer(kind: str, item_id: str, title: str, text: str, *, require_base: bool = False, ask: str | None = None) -> dict[str, Any]:
    """Её ответ на вопрос Студии (17.11, t-ui-answer-fields): в Базу как feedback.said — его видит `tools/factory note news`."""
    text = text.strip()
    if not text:
        raise HTTPException(400, "пустой ответ")
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    try:
        E.emit("feedback.said", "project:dadaria-reels", {"topic": title, "quote": text, "kind": "note", "answer_to": f"{kind}:{item_id}", "task_title": title, "ask": ask},
               actor="user", source="Студия: ответ на вопрос")
    except Exception as e:  # noqa: BLE001 — часть вызовов сохраняет ответ в карточке и при сбое Базы
        print(f"answer: в Базу не записано: {e}")
        if require_base:
            raise HTTPException(503, "Не удалось записать ответ в Базу") from e
    return {"time": now, "text": text}


def _approve_run(fid: str) -> None:
    """t-approve-executor (18.11): одобренная карточка сразу уходит исполнителю — фоновый Claude (Sonnet), без чата.
    Он делает первый шаг по идее (план/черновик + интервью-вопросы ей) и пишет итог в карточку: result, ask."""
    import subprocess, threading
    def work() -> None:
        f = KNOWLEDGE / "findings.json"
        # 18.11 её слова: «не обязательно ждать моего сообщения в чате… после того, как я на кнопку нажала, ты должен начать их
        # собирать… чтобы я не помнила все подряд». Исполнитель собирает карусель целиком, вопросы — только в дополнение.
        car = KNOWLEDGE.parent / "projects/dadaria-reels/carousels"
        prompt = (f"Ты исполнитель контент-завода (~/content-factory). Её одобренная карточка id={fid} в knowledge/findings.json "
                  "(прочитай целиком, answers — её дополнения, часто голосом). ОБЯЗАТЕЛЬНО сначала knowledge/formats/carousels/RULES.md: реф целиком → разбор (шрифты, раскладка) → повтор точь-в-точь, фото только качественные без повторов. СОБЕРИ ГОТОВУЮ КАРУСЕЛЬ, не только план. До показа обязательны node tools/carousel_qa.mjs, независимый Критик всех PNG по .claude/agents/critic.md и tools/factory critic-carousel. Не подменяй оценку речи техническим баллом и не открывай допуск без актуальной рецензии. Используй её ответы как источник, не выдумывай сроки/готовность; портреты по дате не старше двух лет. Задание: "
                  f"папка {car}/<NN>-<коротко>/ (NN — следующий номер) по образцу 02-esli-by-ya (build.py, html, 1080×1350, png/ внутри — "
                  "так она видна в Студии). Сборка: engine/remotion/.venv/bin/python build.py. Фото только качественные: tools/photos_find.py "
                  "или бесплатный сток; скрины Студии: node tools/studio_shot.mjs <папка> /<страница>. Не выдумывать факты о ней: где "
                  "не хватает её истории — бери безопасный вариант и задай 2–4 вопроса. Проверь каждый PNG глазами. caption.txt — подпись "
                  "без длинных тире. Затем в findings.json у карточки: result (что собрано, где смотреть: Студия → «Карусели»), ask "
                  "(вопросы, если есть). Деньги не тратить, ничего не публиковать, не удалять, не коммитить.")
        prompt += (" Перед сборкой прочитай projects/dadaria-reels/carousels/RULES.md. "
                   f"Если есть knowledge/carousel-briefs/{fid}/review-brief.json, перенеси structure и structure_event "
                   "в review-brief.json папки сборки, сохранив существующие поля. Собери слайды в порядке выбранной структуры.")
        cmd = ["claude", "-p", "--model", "sonnet", "--strict-mcp-config", "--output-format", "json",
               "--allowedTools", f"Read Grep Glob Write(/{car}/**) Edit(/{car}/**) Edit(/{f}) Bash(engine/remotion/.venv/bin/python:*) "
               "Bash(python3:*) Bash(node tools/studio_shot.mjs:*) Bash(curl:*) Bash(ls:*) Bash(mkdir:*) Bash(cp:*) Bash(cd:*)",
               "--permission-mode", "dontAsk"]
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=str(KNOWLEDGE.parent), timeout=3600)
            ok = r.returncode == 0
        except Exception as e:  # noqa: BLE001
            ok, r = False, None
            print(f"approve: исполнитель не запустился: {e}")
        with file_lock(f):
            d = json.loads(f.read_text())
            it = next((x for x in d["items"] if x["id"] == fid), None)
            if it is not None:
                it["running"] = False
                if not ok and not it.get("result"):
                    it["result"] = "Исполнитель не справился — Claude доделает в ближайшем чате."
                atomic_text(f, json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    threading.Thread(target=work, daemon=True).start()


class ApproveIn(BaseModel):
    text: str = ""


@app.post("/api/findings/{fid}/approve")
@serialized(lambda *args, **kwargs: KNOWLEDGE / "findings.json")
def findings_approve(fid: str, body: ApproveIn | None = None) -> dict[str, Any]:
    """17.11 её слова: «если я жму approve, то он идёт их и делает… кодексу или тебе, у кого больше лимитов».
    Одобрение идеи → заказ work.requested (kind auto) на проект; исполнителя выбирает дежурный."""
    from . import work as W
    f = KNOWLEDGE / "findings.json"
    data = json.loads(f.read_text())
    it = next((x for x in data["items"] if x["id"] == fid), None)
    if not it:
        raise HTTPException(404, f"нет карточки {fid}")
    if it.get("approved"):
        return {"ok": True, "work": it["approved"]}
    if body and body.text.strip():
        it.setdefault("answers", []).append(_save_answer("finding", fid, it["title"], body.text))
    ev = W.request("project:dadaria-reels", "auto", [f"finding:{fid}"],
                   note=f"Одобрено: «{it['title']}» — сделать по карточке; исполнитель Claude или Кодекс (у кого больше лимитов)")
    it["approved"] = ev["id"]
    it["running"] = True
    atomic_text(f, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    _approve_run(fid)
    return {"ok": True, "work": ev["id"]}


@app.post("/api/findings/idea")
@serialized(lambda *args, **kwargs: KNOWLEDGE / "findings.json")
def findings_idea(body: AnswerIn) -> dict[str, Any]:
    """18.11 её слова: «плашка, что я могу подкидывать идеи, про что я могу рассказать» — новая карточка на странице «Карусели»."""
    t = body.text.strip()
    if not t:
        raise HTTPException(400, "пустая идея")
    f = KNOWLEDGE / "findings.json"
    data = json.loads(f.read_text())
    fid = "idea-" + time.strftime("%m%d-%H%M%S") + "-" + token_hex(3)
    data["items"].insert(0, {"id": fid, "date": time.strftime("%Y-%m-%d"), "kind": "Моя идея", "page": "carousels", "section": "mine",
                             "title": t[:90] + ("…" if len(t) > 90 else ""), "points": [t]})
    atomic_text(f, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    _save_answer("finding", fid, "идея для карусели", t)
    return {"ok": True, "id": fid}


@app.post("/api/transcribe")
async def transcribe(request: Request) -> dict[str, Any]:
    """Микрофон Студии (18.11: диктовка браузера давала service-not-allowed): звук → локальный GigaAM → текст."""
    import subprocess, tempfile
    data = await request.body()
    if not data:
        raise HTTPException(400, "пустая запись")
    rem = KNOWLEDGE.parent / "engine/remotion"
    with tempfile.NamedTemporaryFile(suffix=".webm") as t:
        t.write(data); t.flush()
        from starlette.concurrency import run_in_threadpool
        try:
            r = await run_in_threadpool(subprocess.run, [str(rem / ".venv/bin/python"), "scripts/voice_note.py", t.name], cwd=rem, capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:
            raise HTTPException(504, "Распознавание заняло слишком много времени. Повтори попытку: запись осталась в поле.")
    if r.returncode:
        raise HTTPException(500, "не распозналось: " + r.stderr[-300:])
    return {"text": r.stdout.strip()}


VOICE_DRAFTS = KNOWLEDGE / "me/voice-drafts"  # вне git: куски голосовых правок (t-voice-autosave, 19.11)


def _voice_dir(sid: str) -> Path:
    import re
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,64}", sid):
        raise HTTPException(400, "плохой id записи")
    return VOICE_DRAFTS / sid


@app.post("/api/voice/{sid}/chunk")
async def voice_chunk(sid: str, request: Request, seq: int, page: str = "", field: str = "") -> dict[str, Any]:
    """Кусок записи каждые 3 с: её слова 18.11 «даже если я закрою, резко вырубится интернет… бэкапалось»."""
    await run_in_threadpool(_store_voice_chunk, _voice_dir(sid), seq, await request.body(), sid, page, field)
    return {"ok": True}


def _store_voice_chunk(d: Path, seq: int, data: bytes, sid: str, page: str, field: str) -> None:
    d.mkdir(parents=True, exist_ok=True)
    meta = d / "meta.json"
    with file_lock(meta):
        if data:
            atomic_bytes(d / f"{seq:05d}.part", data)
        if not meta.exists():
            atomic_text(meta, json.dumps({"sid": sid, "page": page, "field": field,
                                          "started": time.strftime("%Y-%m-%dT%H:%M:%S")}, ensure_ascii=False))


@app.get("/api/voice/pending")
def voice_pending(page: str = "") -> list[dict[str, Any]]:
    """Незаконченные записи (не распознаны и не вставлены в поле)."""
    out = []
    for d in sorted(VOICE_DRAFTS.glob("*/meta.json")) if VOICE_DRAFTS.is_dir() else []:
        m = json.loads(d.read_text())
        if (d.parent / "done").exists() or not any(not p.name.startswith(".") for p in d.parent.glob("*.part")):
            continue
        if page and m.get("page") != page:
            continue
        m["parts"] = sum(not p.name.startswith(".") for p in d.parent.glob("*.part"))
        out.append(m)
    return out


@app.post("/api/voice/{sid}/transcribe")
async def voice_transcribe(sid: str) -> dict[str, Any]:
    """Склеить куски (один MediaRecorder → кусочки одного файла) и распознать."""
    return await to_thread.run_sync(_recognize_voice, _voice_dir(sid), limiter=_MEDIA_LIMITER)


def _recognize_voice(d: Path) -> dict[str, Any]:
    import shutil
    import tempfile

    if not d.is_dir():
        raise HTTPException(404, "кусков нет")
    with file_lock(d / "text.txt"):
        parts = sorted(p for p in d.glob("*.part") if not p.name.startswith("."))
        if not parts:
            raise HTTPException(404, "кусков нет")
        rem = KNOWLEDGE.parent / "engine/remotion"
        with tempfile.NamedTemporaryFile(suffix=".webm") as target:
            for part in parts:
                with part.open("rb") as source:
                    shutil.copyfileobj(source, target)
            target.flush()
            try:
                result = subprocess.run([str(rem / ".venv/bin/python"), "scripts/voice_note.py", target.name],
                                        cwd=rem, capture_output=True, text=True, timeout=300)
            except subprocess.TimeoutExpired as e:
                raise HTTPException(504, "истекло время распознавания") from e
            except OSError as e:
                raise HTTPException(503, "распознавание сейчас недоступно") from e
        text = result.stdout.strip()
        if result.returncode or not text:
            raise HTTPException(422, result.stderr.strip()[-400:] or "не удалось распознать запись")
        atomic_text(d / "text.txt", text)
        return {"text": text}


@app.post("/api/voice/{sid}/done")
def voice_done(sid: str) -> dict[str, Any]:
    """Текст попал в поле — запись закрыта (файлы не удаляются)."""
    d = _voice_dir(sid)
    if d.is_dir():
        atomic_text(d / "done", time.strftime("%Y-%m-%dT%H:%M:%S"))
    return {"ok": True}


@app.post("/api/voice/text-draft")
async def voice_text_draft(request: Request) -> dict[str, Any]:
    """Маяк при уходе со страницы: недописанный текст поля → журнал черновиков (на случай, если браузер всё потеряет)."""
    raw = (await request.body()).decode("utf-8", "replace")[:20000]
    try:
        m = json.loads(raw)
    except ValueError:
        raise HTTPException(400, "не JSON")
    if not isinstance(m, dict):
        raise HTTPException(400, "нужен объект JSON")
    if str(m.get("text", "")).strip():
        VOICE_DRAFTS.mkdir(parents=True, exist_ok=True)
        await run_in_threadpool(append_line, VOICE_DRAFTS / "text-drafts.jsonl",
                                json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), **m}, ensure_ascii=False) + "\n")
    return {"ok": True}


@app.post("/api/findings/{fid}/answer")
@serialized(lambda *args, **kwargs: KNOWLEDGE / "findings.json")
def findings_answer(fid: str, body: AnswerIn) -> dict[str, Any]:
    """Ответ на вопрос в карточке «Выводов»: сохраняется в findings.json (answers) и в Базе."""
    f = KNOWLEDGE / "findings.json"
    data = json.loads(f.read_text())
    it = next((x for x in data["items"] if x["id"] == fid), None)
    if not it:
        raise HTTPException(404, f"нет карточки {fid}")
    it.setdefault("answers", []).append(_save_answer("finding", fid, it["title"], body.text, require_base=True, ask=it.get("ask")) | {"ask": it.get("ask")})
    atomic_text(f, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return {"ok": True}


@app.get("/api/doc")
def doc_get(path: str) -> dict[str, Any]:
    """Открыть документ из knowledge/ (список авторов, исследование) прямо в Студии: только .md внутри knowledge/."""
    root = KNOWLEDGE.resolve()
    f = (FACTORY / path).resolve() if not Path(path).is_absolute() else Path(path).resolve()
    if not f.is_relative_to(root) or f.suffix != ".md" or not f.is_file():
        raise HTTPException(404, "нет такого документа")
    return {"path": path, "text": f.read_text()}


COLORS_FILE = KNOWLEDGE / "colors.json"


@app.get("/api/colors")
def colors_get() -> dict[str, str]:
    """Её цвета карточек доски, выводов и рефов (t-ui-colors-all): ключ «вид:id» → #rrggbb."""
    return json.loads(COLORS_FILE.read_text()) if COLORS_FILE.is_file() else {}


class CardColorIn(BaseModel):
    key: str
    color: str  # #rrggbb или "" (снять)


@app.post("/api/colors")
@serialized(lambda *args, **kwargs: COLORS_FILE)
def colors_set(body: CardColorIn) -> dict[str, Any]:
    import re as _re
    if body.color and not _re.fullmatch(r"#[0-9a-fA-F]{6}", body.color):
        raise HTTPException(400, "цвет вида #rrggbb")
    data = colors_get()
    if body.color:
        data[body.key] = body.color.lower()
    else:
        data.pop(body.key, None)
    atomic_text(COLORS_FILE, json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    try:
        E.emit("decision.recorded", "project:dadaria-reels", {"topic": "цвет карточки", "quote": f"{body.key}: {body.color or 'снят'}", "kind": "card_color2"},
               actor="user", source="Студия")
    except Exception as e:  # noqa: BLE001
        print(f"colors: в Базу не записано: {e}")
    return {"ok": True}


@app.get("/api/uniq")
def uniq_get() -> dict[str, Any]:
    f = KNOWLEDGE / "uniq.json"
    data = json.loads(f.read_text()) if f.is_file() else {"videos": {}}
    out = []
    for name, rec in data.get("videos", {}).items():
        vs = []
        for pid, v in rec["variants"].items():
            path = Path(v["file"])
            url = f"/files/renders/{path.relative_to(RENDERS)}" if path.is_file() and path.is_relative_to(RENDERS) else None
            vs.append({**v, "id": pid, "url": url})
        o = Path(rec.get("original", ""))
        orig = f"/files/renders/{o.relative_to(RENDERS)}" if rec.get("original") and o.is_file() and o.is_relative_to(RENDERS) else None
        out.append({"key": name, "name": rec.get("title") or name, "made": rec.get("made"), "original": orig, "source": rec.get("source"), "variants": vs})
    return {"videos": out}


class UniqMarkIn(BaseModel):
    video: str
    variant: str
    mark: str  # posted | skip | maybe | ""


@app.post("/api/uniq/mark")
@serialized(lambda *args, **kwargs: KNOWLEDGE / "uniq")
def uniq_mark(body: UniqMarkIn) -> dict[str, Any]:
    """Цвет плашки версии (её решение 17.11: «цветами выбирала… выложила или нет»)."""
    if body.mark not in ("posted", "skip", "maybe", ""):
        raise HTTPException(400, "mark: posted | skip | maybe")
    f = KNOWLEDGE / "uniq.json"
    data = json.loads(f.read_text())
    v = data.get("videos", {}).get(body.video, {}).get("variants", {}).get(body.variant)
    if v is None:
        raise HTTPException(404, "нет такой версии")
    v["mark"] = body.mark
    atomic_text(f, json.dumps(data, ensure_ascii=False, indent=1))
    E.emit("decision.recorded", "project:dadaria-reels", {"topic": "уникализация: отметка версии", "quote": f"{body.video}/{body.variant}: {body.mark or 'снята'}", "kind": "uniq_mark"}, actor="user", source="Студия: уникализация")
    return {"ok": True}


# ---------- Threads (её «да» 16.11): режим, темы, очередь постов; публикует tools/threads_queue.py ----------
THREADS_FILE = KNOWLEDGE / "threads.json"
THREADS_STATUSES = ("draft", "approved", "rejected")


@app.get("/api/threads")
def threads_get() -> dict[str, Any]:
    return json.loads(THREADS_FILE.read_text())


class ThreadsPostIn(BaseModel):
    status: str | None = None
    text: str | None = None


@app.post("/api/threads/post/{post_id}")
@serialized(lambda *args, **kwargs: THREADS_FILE)
def threads_post_set(post_id: str, body: ThreadsPostIn) -> dict[str, Any]:
    """Её решение по посту: одобрить / вернуть в черновик / отклонить, правка текста (≤ 500 знаков). Опубликованные не меняются."""
    data = json.loads(THREADS_FILE.read_text())
    p = next((x for x in data["posts"] if x["id"] == post_id), None)
    if not p:
        raise HTTPException(404, f"нет поста {post_id}")
    if p["status"] == "published":
        raise HTTPException(409, "пост уже опубликован")
    if body.text is not None:
        if not body.text.strip() or len(body.text) > 500:
            raise HTTPException(400, "текст 1–500 знаков")
        if "—" in body.text:
            raise HTTPException(400, "длинное тире «—» палит нейронку — замените на запятую или точку")
        p["text"] = body.text
    if body.status is not None:
        if body.status not in THREADS_STATUSES:
            raise HTTPException(400, "статус: draft / approved / rejected")
        p["status"] = body.status
    atomic_text(THREADS_FILE, json.dumps(data, ensure_ascii=False, indent=1))
    try:
        E.emit("decision.recorded", "project:dadaria-reels", {"kind": "threads_post", "post": post_id, "status": p["status"],
               **({"text": body.text} if body.text is not None else {})}, actor="user", source="Студия: Threads")
    except Exception as e:  # noqa: BLE001 — решение уже сохранено
        print(f"threads: в Базу не записано: {e}")
    return {"ok": True}


class PlanAnswerIn(BaseModel):
    text: str


@app.post("/api/plan/task/{task_id}/answer")
@serialized(lambda *args, **kwargs: PLAN_FILE)
def plan_answer(task_id: str, body: PlanAnswerIn) -> dict[str, Any]:
    """Её ответ на карточку «ждёт тебя» (16.11: «возможность мне ответить на вопрос или убрать его»): ответ в карточку и в Ленту правок,
    карточка возвращается Claude в очередь."""
    text = body.text.strip()
    if not text:
        raise HTTPException(400, "пустой ответ")
    data = json.loads(PLAN_FILE.read_text())
    task = next((t for t in data["tasks"] if t["id"] == task_id), None)
    if not task:
        raise HTTPException(404, f"нет задачи {task_id}")
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    # 16.11 ловушка: тема «task:…» Базой не принимается → 500 после записи, ответ казался потерянным. Сначала План, База — не роняет ответ.
    task.setdefault("answers", []).append({"time": now, "text": text})
    task["status"] = "queue"
    atomic_text(PLAN_FILE, json.dumps(data, ensure_ascii=False, indent=2))
    try:
        E.emit("feedback.said", "project:dadaria-reels", {"quote": text, "kind": "note", "task": task_id, "topic": task["title"], "task_title": task["title"]},
               actor="user", source="Студия: ответ на карточку")
    except Exception as e:  # noqa: BLE001 — ответ уже сохранён в плане
        print(f"plan_answer: в Базу не записано: {e}")
    return {"ok": True}


class PlanBoardIn(BaseModel):
    board: str


PLAN_COLUMNS = [  # колонки доски по умолчанию; её свои колонки — plan.json → columns (её решение 11.11)
    {"id": "key", "name": "Ключевое", "sub": "без этого Студия не работает сама", "color": "#141414"},
    {"id": "important", "name": "Важное", "sub": "следом за ключевым", "color": "#f4f9e6"},
    {"id": "later", "name": "Потом", "sub": "когда дойдём", "color": "#e3f0ff"},
    {"id": "idea", "name": "Идеи и гипотезы", "sub": "попробовать", "color": "#efeaff"},
]


class PlanColumnsIn(BaseModel):
    columns: list[dict[str, str]]


@app.post("/api/plan/columns")
@serialized(lambda *args, **kwargs: PLAN_FILE)
def plan_columns(body: PlanColumnsIn) -> dict[str, Any]:
    """Она создала, переименовала, перекрасила или переставила колонки доски: весь список целиком. Колонку с задачами удалить нельзя."""
    cols = [{"id": c["id"], "name": c.get("name", "").strip() or "Без названия", "sub": c.get("sub", ""), "color": c.get("color", "#eef0f3")}
            for c in body.columns if c.get("id")]
    if not cols:
        raise HTTPException(400, "нужна хотя бы одна колонка")
    data = json.loads(PLAN_FILE.read_text())
    ids = {c["id"] for c in cols}
    lost = [t["title"] for t in data["tasks"] if t.get("board", "later") not in ids and t.get("status") != "dropped"]
    if lost:
        raise HTTPException(400, f"в колонке есть задачи: {lost[0]}")
    data["columns"] = cols
    atomic_text(PLAN_FILE, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    E.emit("decision.recorded", "ws:factory", {"topic": "колонки доски", "quote": ", ".join(c["name"] for c in cols), "kind": "plan"},
           actor="user", source="studio:board")
    return {"ok": True}


@app.post("/api/plan/task/{task_id}/board")
@serialized(lambda *args, **kwargs: PLAN_FILE)
def plan_task_board(task_id: str, body: PlanBoardIn) -> dict[str, Any]:
    """Она перетащила карточку в другую колонку доски (studio-ui п. 60): файл плана + событие в Базе."""
    data = json.loads(PLAN_FILE.read_text())
    boards = [c["id"] for c in data.get("columns", PLAN_COLUMNS)]
    if body.board not in boards:
        raise HTTPException(400, f"колонка одна из: {', '.join(boards)}")
    task = next((t for t in data["tasks"] if t["id"] == task_id), None)
    if not task:
        raise HTTPException(404, f"нет задачи {task_id}")
    task["board"] = body.board
    atomic_text(PLAN_FILE, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    E.emit("decision.recorded", "ws:factory", {"topic": "колонка задачи на доске", "quote": f"{task['title']}: {body.board}", "kind": "plan"},
           actor="user", source="studio:board")
    return {"ok": True}


class PlanIdeaIn(BaseModel):
    text: str


@app.post("/api/plan/idea")
@serialized(lambda *args, **kwargs: PLAN_FILE)
def plan_idea(body: PlanIdeaIn) -> dict[str, Any]:
    """Она записала идею в пузыре «Твои идеи»: карточка в колонке «Идеи», цитата целиком; Claude потом формулирует по SMART."""
    text = body.text.strip()
    if not text:
        raise HTTPException(400, "пустая идея")
    data = json.loads(PLAN_FILE.read_text())
    tid = "i-" + datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + token_hex(3)
    data["tasks"].append({"id": tid, "title": text[:80] + ("…" if len(text) > 80 else ""), "said": datetime.now().strftime("%d.%m"),
                          "quote": text, "status": "queue", "kind": "idea", "board": "idea", "raw": True})
    atomic_text(PLAN_FILE, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    E.emit("decision.recorded", "ws:factory", {"topic": "её идея", "quote": text, "kind": "plan"}, actor="user", source="studio:idea")
    return {"ok": True, "id": tid}


@app.post("/api/me/unseen")
def me_unseen(body: SeenIn) -> dict[str, Any]:
    """Вернуть пункт в «Мне» (нажала «Посмотрела» по ошибке)."""
    from . import autopilot
    autopilot.unseen(body.key)
    return {"ok": True}


class PlaceIn(BaseModel):
    path: str
    video: str


@app.post("/api/me/place")
def me_place(body: PlaceIn) -> dict[str, Any]:
    from . import autopilot
    autopilot.resolve_unmatched(body.path, body.video)
    _fresh()
    return {"ok": True}


@app.get("/api/jobs")
def jobs() -> dict[str, Any]:
    from . import queue
    orders = []
    for r in W.requests()[::-1][:15]:
        subj = r["event"]["subject"]
        st = W.status(subj) or {}
        orders.append({"id": r["event"]["id"], "time": r["event"]["time"], "subject": subj, "kind": r["event"]["data"]["kind"],
                       "items": len(r["event"]["data"].get("items", [])), "stage": st.get("stage_name", ""),
                       "note": st.get("note", ""), "eta": st.get("eta")})
    types = ("work.requested", "work.updated", "job.started", "job.finished", "job.failed", "clip.decision", "video.draft")
    journal = [{"id": e["id"], "time": e["time"], "type": e["type"], "subject": e.get("subject", ""),
                "text": str(e["data"].get("note") or e["data"].get("stage") or e["data"].get("verdict") or e["data"].get("step") or "")[:140]}
               for e in E.find(types)[-40:][::-1]]
    return {"waiting": queue.waiting(), "recent": E.find(("job.started", "job.finished", "job.failed"))[-30:][::-1],
            "orders": orders, "journal": journal}


def _served(root: Path, path: str) -> FileResponse:
    target = (root / path).resolve()
    if not target.is_relative_to(root.resolve()) or not target.is_file():
        raise HTTPException(404)
    return FileResponse(target)


@app.get("/base/images/{path:path}")
def base_file(path: str) -> FileResponse:
    """Картинки Базы (кадры, листы, палитры) — только из base/images."""
    return _served(SERVED["base"], path)


@app.get("/files/vk-group/index.html")
def vk_group_artwork() -> FileResponse:
    return _served(VK_GROUP / "assets", "index.html")


@app.get("/files/vk-group/{design}/{filename}")
def vk_group_png(design: str, filename: str) -> FileResponse:
    v2 = {"_board.png", "desktop.png", "avatar.png", "pin.png",
          *(f"live-0{i}.png" for i in range(1, 5)), *(f"offer-0{i}.png" for i in range(1, 4)),
          *(f"menu-{m}.png" for m in ("start", "club", "experts", "brands", "telegram"))}
    if design == "v2":  # 26.11: оформление ВК по её рефу Neurofam (Codex 413, PNG — Claude)
        if filename not in v2:
            raise HTTPException(404)
    elif design not in {"gate", "relay", "floor"} or filename not in {
        "avatar.png", "desktop.png", "mobile.png", "wide.png", "crop.png",
        "menu-clips.png", "menu-start.png",
    }:
        raise HTTPException(404)
    return _served(VK_GROUP / "assets", f"{design}/{filename}")


@app.get("/files/{area}/{path:path}")
def area_file(area: str, path: str) -> FileResponse:
    """Вставки и шрифты для Медиатеки — только из своих папок."""
    if area not in SERVED or area == "base":
        raise HTTPException(404)
    return _served(SERVED[area], path)



# ---------- Фото: выбери (её решение 19.11: «подбери кандидатов, а я отмечу галочками») ----------
# Быстрый набор портретов для каруселей: её вкус решает, Claude берёт только отмеченные.
POOL_DIR = PROJECTS / "dadaria-reels" / "media" / "photo-pool"
PICK_FILE = KNOWLEDGE / "photo-pick.json"
PICK_THUMBS = CACHE / "photo-pick-thumbs"


def _pick_candidates() -> list[str]:
    files: list[str] = []
    for f in sorted(x for x in (POOL_DIR / "gallery-1119").glob("*.jpg") if not x.name.startswith("_")):
        files.append(str(f.relative_to(POOL_DIR)))
    for f in sorted((POOL_DIR.parent / "selfies-1118" / "jpg").glob("*.jpg")):
        files.append("../selfies-1118/jpg/" + f.name)
    try:
        for x in json.loads((POOL_DIR / "pool.json").read_text()):
            if isinstance(x, dict) and x.get("есть_лицо") and "мужчина" not in str(x.get("тема", "")):
                files.append(x["file"])
    except (OSError, ValueError):
        pass
    seen: set[str] = set()
    return [f for f in files if not (f in seen or seen.add(f)) and (POOL_DIR / f).is_file()]


def _pick_state() -> dict[str, Any]:
    try:
        return json.loads(PICK_FILE.read_text())
    except FileNotFoundError:
        return {"picked": [], "rejected": []}


@app.get("/api/photo-pick")
def photo_pick_get() -> dict[str, Any]:
    st = _pick_state()
    return {"candidates": _pick_candidates(), "picked": st.get("picked", []), "rejected": st.get("rejected", [])}


@app.get("/api/photo-pick/img")
async def photo_pick_img_route(f: str) -> FileResponse:
    return await to_thread.run_sync(photo_pick_img, f, limiter=_MEDIA_LIMITER)


def photo_pick_img(f: str) -> FileResponse:
    src = (POOL_DIR / f).resolve()
    if not src.is_relative_to(POOL_DIR.parent.resolve()) or not src.is_file():
        raise HTTPException(404, "нет фото")
    PICK_THUMBS.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(f"{src}:{src.stat().st_mtime_ns}".encode()).hexdigest()[:24]
    th = PICK_THUMBS / f"{key}.jpg"
    with file_lock(th):
        if not th.is_file():
            try:
                with replacement(th) as tmp:
                    subprocess.run(["sips", "-Z", "600", str(src), "--out", str(tmp)],
                                   capture_output=True, timeout=15, check=True)
                    if not tmp.stat().st_size:
                        raise OSError("пустая миниатюра")
            except (OSError, subprocess.SubprocessError):
                return FileResponse(src)
    return FileResponse(th if th.is_file() else src, headers={"Cache-Control": "max-age=86400"})


class PhotoPickIn(BaseModel):
    file: str
    mark: str  # picked | rejected | none


@app.post("/api/photo-pick")
@serialized(lambda *args, **kwargs: PICK_FILE)
def photo_pick_set(body: PhotoPickIn) -> dict[str, Any]:
    if body.mark not in {"picked", "rejected", "none"}:
        raise HTTPException(400, "неизвестная отметка фото")
    st = _pick_state()
    picked = [x for x in st.get("picked", []) if x != body.file]
    rejected = [x for x in st.get("rejected", []) if x != body.file]
    if body.mark == "picked":
        picked.append(body.file)
    elif body.mark == "rejected":
        rejected.append(body.file)
    atomic_text(PICK_FILE, json.dumps({"picked": picked, "rejected": rejected}, ensure_ascii=False, indent=1))
    try:
        E.emit("decision.recorded", "project:dadaria-reels", {"kind": "photo_pick", "topic": "фото для каруселей", "quote": f"{body.mark}: {body.file}", "file": body.file, "mark": body.mark},
               actor="user", source="Студия: Фото")
    except Exception as e:  # noqa: BLE001
        print(f"photo-pick: в Базу не записано: {e}")
    return {"ok": True, "picked": len(picked)}


# ---------- Telegram (её «да» 19.11: «папка Telegram, выкладывать туда Telegram-посты»): черновики постов канала ----------
TG_FILE = PROJECTS / "tg-channel" / "posts.json"


TG_WARM_FILE = KNOWLEDGE / "tg-channel.json"


def _telegram_data(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return {"channel": "", "posts": []}


def _telegram_file(post_id: str) -> Path:
    return TG_WARM_FILE if post_id.startswith("tg-warm-") else TG_FILE


@app.get("/api/telegram")
def telegram_get() -> dict[str, Any]:
    current = _telegram_data(TG_FILE)
    warm = _telegram_data(TG_WARM_FILE)
    return {**current, "posts": [*warm["posts"], *current["posts"]]}


class TelegramPostIn(ThreadsPostIn):
    note: str | None = None
    before: str | None = None


@app.post("/api/telegram/post/{post_id}")
@serialized(lambda post_id, body: _telegram_file(post_id))
def telegram_post_set(post_id: str, body: TelegramPostIn) -> dict[str, Any]:
    from difflib import unified_diff

    path = _telegram_file(post_id)
    data = _telegram_data(path)
    p = next((x for x in data["posts"] if x["id"] == post_id), None)
    if not p:
        raise HTTPException(404, f"нет поста {post_id}")
    before = p["text"]
    after = body.text if body.text is not None else before
    note = body.note.strip() if body.note is not None else None
    status = body.status if body.status is not None else p["status"]
    if not after.strip() or note == "":
        raise HTTPException(400, "пустой текст")
    if body.status is not None and status not in ("draft", "approved", "rejected", "published"):
        raise HTTPException(400, "статус: draft / approved / rejected / published")
    if body.before is not None and before != body.before and before != after:
        raise HTTPException(409, "Текст поста уже изменился. Скопируй свою версию и обнови страницу.")

    changed = before != after
    if path == TG_WARM_FILE:
        if status == "published" and p["status"] != "published":
            raise HTTPException(400, "Публикацию отмечает очередь Telegram")
        if (p["status"] == "published" or data.get("pending_post") == post_id) and (
            changed or status != p["status"]
        ):
            raise HTTPException(409, "Пост отправлен или ожидает сверки отправки")
        if len(after) > 4096:
            raise HTTPException(400, "Текст Telegram должен содержать до 4096 знаков")
        if changed:
            status = "draft"
    save = changed or status != p["status"]
    if not save and not note:
        return {"ok": True, "event": None, "post": p}

    title = p.get("title") or post_id
    event_data = {"post": post_id, "topic": f"Telegram: {title}", "status": status}
    if changed or note:
        diff = "\n".join(unified_diff(before.split("\n"), after.split("\n"), "до", "после", lineterm=""))
        event_type = "feedback.said"
        event_data.update(kind="fix" if changed else "note", quote=note or after,
                          before=before, after=after, diff=diff)
    else:
        event_type = "decision.recorded"
        event_data.update(kind="telegram_post", quote=f"{post_id}: {status}")

    def record():
        return E.emit(event_type, "project:tg-channel", event_data, actor="user", source="Студия: Telegram")

    if save:
        p.update(text=after, status=status)
        # Снимок подготавливается до записи в Базу и становится виден только после неё.
        with replacement(path) as tmp:
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            event = record()
    else:
        event = record()
    return {"ok": True, "event": event["id"], "post": p}


# ---------- Исследования (её просьба 20.11: «группа папок реально классных исследований… открывать по кнопке… чтобы можно было переслать») ----------
RESEARCH_DIR = KNOWLEDGE / "research"
CAROUSEL_THEMES = KNOWLEDGE / "formats/carousels/themes-2026-11-25.md"
# «Для тебя» — бизнес-модели, рынки, продукты, чужие реализации; остальное — внутренняя кухня завода.
RESEARCH_FOR_HER = ("рынок", "окупаем", "продукт", "воронк", "трафик", "бот", "монетиз", "голуб", "бизнес", "конкурент", "trendsee",
                    "бушман", "дейтинг", "канал", "автопостинг", "reels", "цифровая", "подар", "телеграм", "карусел", "хуки", "триггер", "сценарист")
RESEARCH_INNER = ("ошибк", "аудит", "кнопки студии", "проверка передачи", "логика вставок", "лимиты claude", "capcut", "голос даши")


def _md_html(md: str) -> str:
    """Простой Markdown → HTML без сторонних пакетов: заголовки, списки, таблицы, ссылки, жирный, код."""
    import html as H
    import re as R

    def inline(t: str) -> str:
        t = H.escape(t)
        t = R.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = R.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
        # 25.11: картинки своих файлов Студии (страница «Стили анимации — выбери»)
        t = R.sub(r"!\[([^\]]*)\]\((/files/[^)\s]+)\)", r'<img src="\2" alt="\1" style="max-width:320px;border-radius:8px;margin:4px">', t)
        t = R.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noreferrer">\1</a>', t)
        t = R.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r"\1", t)
        t = R.sub(r"(?<![\"=>])(https?://[^\s<]+)", r'<a href="\1" target="_blank" rel="noreferrer">\1</a>', t)
        return t
    out, lst, tbl = [], None, []
    def flush():
        nonlocal lst, tbl
        if lst:
            out.append(f"</{lst}>"); lst = None
        if tbl:
            rows = [r for r in tbl if not R.match(r"^\|?\s*:?-{2,}", r)]
            cells = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
            out.append("<table>" + "".join(("<tr>" + "".join(f"<{'th' if i == 0 else 'td'}>{inline(c)}</{'th' if i == 0 else 'td'}>" for c in cells(r)) + "</tr>") for i, r in enumerate(rows)) + "</table>")
            tbl = []
    for line in md.splitlines():
        m = R.match(r"^(#{1,4})\s+(.*)", line)
        if line.strip().startswith("|"):
            if lst: out.append(f"</{lst}>"); lst = None
            tbl.append(line); continue
        if tbl: flush()
        if m:
            flush(); n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); continue
        mu = R.match(r"^\s*[-*]\s+(.*)", line); mo = R.match(r"^\s*\d+[.)]\s+(.*)", line)
        if mu or mo:
            kind = "ul" if mu else "ol"
            if lst != kind:
                flush(); out.append(f"<{kind}>"); lst = kind
            out.append(f"<li>{inline((mu or mo).group(1))}</li>"); continue
        if not line.strip():
            flush(); continue
        if line.startswith(">"):
            flush(); out.append(f"<blockquote>{inline(line.lstrip('> '))}</blockquote>"); continue
        flush(); out.append(f"<p>{inline(line)}</p>")
    flush()
    return "\n".join(out)


def _research_files() -> list[Path]:
    return sorted((f for f in RESEARCH_DIR.glob("*.md") if f.name != "README.md"), key=lambda f: f.name, reverse=True)


@app.get("/api/research")
def research_list() -> list[dict[str, Any]]:
    out = []
    for f in _research_files():
        text = f.read_text(encoding="utf-8", errors="ignore")
        first = next((l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("#")), f.stem)
        low = (f.name + " " + first).lower()
        out.append({"file": f.name, "title": first, "date": f.name[:10] if f.name[:4].isdigit() else "",
                    "words": len(text.split()), "for_her": any(k in low for k in RESEARCH_FOR_HER) and not any(k in low for k in RESEARCH_INNER)})
    return out


def _research_file(name: str) -> Path:
    vk_docs = {"vk-group-summary.md": "SUMMARY.md", "vk-group-copy.md": "copy.md",
               "vk-group-checklist.md": "checklist.md"}
    if name in vk_docs:
        vk_doc = VK_GROUP / vk_docs[name]
        if vk_doc.is_file():
            return vk_doc
    if name == CAROUSEL_THEMES.name and CAROUSEL_THEMES.is_file():
        return CAROUSEL_THEMES
    f = (RESEARCH_DIR / name).resolve()
    if f.parent != RESEARCH_DIR.resolve() or f.suffix != ".md" or not f.is_file():
        raise HTTPException(404, "нет исследования")
    return f


@app.get("/api/research/doc/{name}")
def research_doc(name: str) -> dict[str, Any]:
    f = _research_file(name)
    return {"file": name, "html": _md_html(f.read_text(encoding="utf-8"))}


class ResearchNoteIn(BaseModel):
    text: str


@app.get("/api/research/notes/{name}")
def research_notes(name: str) -> list[dict[str, Any]]:
    """Её ответы/вопросы к исследованию (20.11: «дай мне отвечать на исследования, в том числе голосом»)."""
    f = _research_file(name)
    return [{"id": e["id"], "time": e["time"], "text": e["data"].get("quote", "")}
            for e in E.find("feedback.said", f"shelf:research/{f.name}")]


@app.post("/api/research/notes/{name}")
def research_note(name: str, body: ResearchNoteIn) -> dict[str, Any]:
    f = _research_file(name)
    text = body.text.strip()
    if not text:
        raise HTTPException(400, "пустой ответ")
    ev = E.emit("feedback.said", f"shelf:research/{f.name}", {"quote": text, "kind": "note", "topic": f.name},
                actor="user", source="Студия: Исследования")
    return {"event": ev["id"]}


@app.get("/api/research/print/{name}")
def research_print(name: str) -> Response:
    """Отдельная страница для пересылки: открыть → ⌘P → «Сохранить как PDF»."""
    f = _research_file(name)
    body = _md_html(f.read_text(encoding="utf-8"))
    css = ("body{font:16px/1.55 -apple-system,Helvetica,Arial,sans-serif;max-width:820px;margin:40px auto;padding:0 20px;color:#222}"
           "h1{font-size:28px}h2{font-size:21px;margin-top:28px}a{color:#9a365e}table{border-collapse:collapse;margin:12px 0}"
           "td,th{border:1px solid #ddd;padding:6px 8px;vertical-align:top}blockquote{border-left:3px solid #ddd;margin:8px 0;padding-left:12px;color:#555}"
           "code{background:#f4f4f4;padding:1px 4px;border-radius:4px}")
    return Response(f'<!doctype html><meta charset="utf-8"><title>{f.stem}</title><style>{css}</style>{body}', media_type="text/html")


if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{full:path}")
    def spa(full: str) -> Response:
        """Любой адрес страницы отдаёт интерфейс (маршруты внутри React). index.html не кэшируется — иначе после сборки
        браузер показывает прежнюю версию; файлы сборки с хешем в имени кэшировать можно."""
        if full == "api" or full.startswith("api/"):
            raise HTTPException(404, "нет такого адреса API")
        try:
            html = (DIST / "index.html").read_bytes()
        except FileNotFoundError as e:
            raise HTTPException(503, "интерфейс Студии обновляется", headers={"Retry-After": "2"}) from e
        return Response(html, media_type="text/html", headers={"Cache-Control": "no-cache"})


def serve(port: int = 8765) -> None:
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
