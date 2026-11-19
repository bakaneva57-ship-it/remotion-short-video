"""Живая правка карусели в Студии. Текст и положение сохраняются в src/*-overrides.json."""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from .paths import PROJECTS

router = APIRouter()
# 19.11 вечер: chrome-headless-shell зависал (60 с, без PNG) — обычный Chrome в headless снимает за 3 с без окна; shell — запасной
_SYSTEM_CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
CHROME = str(_SYSTEM_CHROME if _SYSTEM_CHROME.exists() else Path(__file__).resolve().parents[2] / "engine/remotion/node_modules/.remotion/chrome-headless-shell/mac-arm64/chrome-headless-shell-mac-arm64/chrome-headless-shell")
_lock = threading.Lock()
ASSET_EXT = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".svg", ".otf", ".ttf", ".woff", ".woff2"}


def _overrides(module: str):
    spec = importlib.util.spec_from_file_location(module, PROJECTS / f"dadaria-reels/carousels/{module}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _folder(project: str, name: str) -> Path:
    f = (PROJECTS / project / "carousels" / name).resolve()
    if not f.is_relative_to(PROJECTS.resolve()) or not (f / "html").is_dir():
        raise HTTPException(404, "нет такой карусели")
    return f


def _slide(folder: Path, num: str) -> Path:
    if not re.fullmatch(r"\d{2}", num) or not (folder / "html" / f"{num}.html").is_file():
        raise HTTPException(404, "нет такого слайда")
    return folder / "html" / f"{num}.html"


def edits(folder: Path) -> list[dict]:
    try:
        return json.loads((folder / "manual-edits.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def render_png(html_file: Path, out: Path) -> None:
    tmp = out.with_suffix(".tmp.png")
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--screenshot={tmp}", "--window-size=1080,1350", html_file.as_uri()], capture_output=True, timeout=60)
    if r.returncode or not tmp.exists():
        raise HTTPException(500, "Chrome не снял слайд: " + r.stderr.decode()[-200:])
    tmp.replace(out)


@router.get("/api/carousels/asset")
def asset(path: str) -> FileResponse:
    """Файлы, на которые ссылается html слайда (file:// в браузере из http-страницы закрыт)."""
    f = Path(path).resolve()
    if not f.is_relative_to(PROJECTS.resolve()) or f.suffix.lower() not in ASSET_EXT or not f.is_file():
        raise HTTPException(404)
    return FileResponse(f, headers={"Cache-Control": "max-age=300"})


@router.get("/api/carousels/{project}/{name}/live/{num}.html")
def live_html(project: str, name: str, num: str) -> HTMLResponse:
    folder = _folder(project, name)
    with _lock:
        layout = _overrides("layoutoverrides")
        page = layout.apply(_slide(folder, num).read_text(encoding="utf-8"),
                            layout.load(folder).get(num, {}), live=True)
    page = re.sub(r"file://(/[^\"')\s]+)", lambda m: "/api/carousels/asset?path=" + quote(m.group(1)), page)
    # относительные ../assets/… считаем от папки карусели
    base = f"/api/carousels/{project}/{name}/live-file/"
    page = re.sub(r'(src=")\.\./([^"]+)"', lambda m: f'{m.group(1)}{base}{m.group(2)}"', page)
    return HTMLResponse(page, headers={"Cache-Control": "no-store"})


@router.get("/api/carousels/{project}/{name}/live-file/{rel:path}")
def live_file(project: str, name: str, rel: str) -> FileResponse:
    folder = _folder(project, name)
    f = (folder / rel).resolve()
    if not f.is_relative_to(folder) or f.suffix.lower() not in ASSET_EXT or not f.is_file():
        raise HTTPException(404)
    return FileResponse(f)


@router.get("/api/carousels/{project}/{name}/live-png/{num}.png")
def live_png(project: str, name: str, num: str) -> FileResponse:
    """Текущий PNG слайда для скачивания сразу после правки (без допуска Критика: это её собственная правка)."""
    folder = _folder(project, name)
    _slide(folder, num)
    f = folder / "png" / f"{num}.png"
    if not f.is_file():
        raise HTTPException(404)
    return FileResponse(f, media_type="image/png", filename=f"{name}-{num}.png", headers={"Cache-Control": "no-store"})


def _snapshot(folder: Path, *, draft: Path | None = None) -> None:
    if not (folder / "manual-edits.json").exists():
        snap = folder / f"old-before-live-edit-{time.strftime('%Y%m%d-%H%M%S')}-{time.time_ns()}"
        snap.mkdir()
        shutil.copytree(folder / "html", snap / "html",
                        ignore=shutil.ignore_patterns(draft.name) if draft else None)
        shutil.copytree(folder / "png", snap / "png")


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, indent=1) + "\n"


class EditIn(BaseModel):
    cur: str   # текст узла сейчас
    text: str  # новый текст
    nth: int = 0  # какой по счёту такой узел на слайде


@router.post("/api/carousels/{project}/{name}/edit/{num}")
def edit(project: str, name: str, num: str, body: EditIn) -> dict:
    folder = _folder(project, name)
    f = _slide(folder, num)
    cur, new = body.cur.strip(), body.text.strip()
    if not new:
        raise HTTPException(422, "пустой текст")
    if cur == new:
        return {"changed": False}
    TO = _overrides("textoverrides")
    with _lock:
        page = f.read_text(encoding="utf-8")
        out = TO.replace_nth(page, cur, new, body.nth)
        if out is None:
            raise HTTPException(422, "не нашёл этот текст в слайде (в нём есть разметка?)")
        _snapshot(folder)
        f.write_text(out, encoding="utf-8")
        render_png(f, folder / "png" / f"{num}.png")
        # источник: src/text-overrides.json, чтобы build.py не стёр правку
        (folder / "src").mkdir(exist_ok=True)
        ov = TO.load(folder)
        lst = ov.setdefault(num, [])
        hit = next((e for e in lst if e["text"] == cur), None)
        if hit:
            hit["text"] = new
        else:
            lst.append({"orig": cur, "text": new, "nth": body.nth})
        (folder / "src/text-overrides.json").write_text(_json(ov), encoding="utf-8")
        log = edits(folder)
        log.append({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "slide": num, "from": cur, "to": new})
        (folder / "manual-edits.json").write_text(_json(log), encoding="utf-8")
    return {"changed": True, "edits": len(log)}


class MoveIn(BaseModel):
    block: str
    dx: int = Field(ge=-100_000, le=100_000)
    dy: int = Field(ge=-100_000, le=100_000)


@router.post("/api/carousels/{project}/{name}/layout/{num}")
def move(project: str, name: str, num: str, body: MoveIn) -> dict:
    return _save_layout(project, name, num, body)


@router.delete("/api/carousels/{project}/{name}/layout/{num}")
def reset_layout(project: str, name: str, num: str) -> dict:
    return _save_layout(project, name, num, None)


def _replace_layout_files(staging: Path, files: list[tuple[Path, Path]]) -> None:
    backups = {}
    for index, (_, target) in enumerate(files):
        if target.exists():
            backups[target] = staging / f"backup-{index}"
            shutil.copy2(target, backups[target])
    replaced = []
    try:
        for draft, target in files:
            draft.replace(target)
            replaced.append(target)
    except OSError:
        for target in reversed(replaced):
            if target in backups:
                backups[target].replace(target)
            else:
                target.unlink()
        raise


def _save_layout(project: str, name: str, num: str, move: MoveIn | None) -> dict:
    folder = _folder(project, name)
    layout = _overrides("layoutoverrides")
    with _lock:
        slide = _slide(folder, num)
        page = slide.read_text(encoding="utf-8")
        overrides = layout.load(folder)
        before = overrides.get(num, {})
        after = before.copy() if move else {}
        if move:
            if move.block not in layout.blocks(page):
                raise HTTPException(422, "блок не найден на слайде")
            if move.dx or move.dy:
                after[move.block] = {"dx": move.dx, "dy": move.dy}
            else:
                after.pop(move.block, None)
        if before == after:
            return {"changed": False}

        if after:
            overrides[num] = after
        else:
            overrides.pop(num, None)
        log = edits(folder)
        log.append({
            "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "slide": num,
            "kind": "layout",
            "from": before,
            "to": after,
        })

        (folder / "src").mkdir(exist_ok=True)
        # Временный HTML лежит рядом со слайдом, чтобы сохранились относительные ссылки.
        with tempfile.TemporaryDirectory(dir=folder) as staging_dir, tempfile.NamedTemporaryFile(
            mode="w", suffix=".html", dir=slide.parent, encoding="utf-8", delete=False
        ) as draft:
            staging = Path(staging_dir)
            draft_html = Path(draft.name)
            try:
                draft.write(layout.apply(page, after))
                draft.close()
                draft_png = staging / "slide.png"
                draft_overrides = staging / "layout-overrides.json"
                draft_log = staging / "manual-edits.json"
                draft_overrides.write_text(_json(overrides), encoding="utf-8")
                draft_log.write_text(_json(log), encoding="utf-8")
                render_png(draft_html, draft_png)
                _snapshot(folder, draft=draft_html)
                _replace_layout_files(staging, [
                    (draft_html, slide),
                    (draft_png, folder / "png" / f"{num}.png"),
                    (draft_overrides, folder / "src/layout-overrides.json"),
                    (draft_log, folder / "manual-edits.json"),
                ])
            finally:
                draft_html.unlink(missing_ok=True)
    return {"changed": True, "edits": len(log)}
