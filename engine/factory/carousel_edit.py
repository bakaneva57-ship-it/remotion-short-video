"""Живая правка текста карусели в Студии (19.11): html слайда в iframe, правка узла → POST → html + PNG пересобраны сразу.
Правки пишутся в src/text-overrides.json (их применяет bravesafe.render, build.py их не стирает) и в manual-edits.json (пометка «правлено вручную»)."""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from .paths import PROJECTS

router = APIRouter()
CHROME = str(Path(__file__).resolve().parents[2] / "engine/remotion/node_modules/.remotion/chrome-headless-shell/mac-arm64/chrome-headless-shell-mac-arm64/chrome-headless-shell")  # без иконки в Доке (19.11)
_lock = threading.Lock()
ASSET_EXT = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".svg", ".otf", ".ttf", ".woff", ".woff2"}


def _TO():
    spec = importlib.util.spec_from_file_location("textoverrides", PROJECTS / "dadaria-reels/carousels/textoverrides.py")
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
    page = _slide(folder, num).read_text(encoding="utf-8")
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
    TO = _TO()
    with _lock:
        page = f.read_text(encoding="utf-8")
        out = TO.replace_nth(page, cur, new, body.nth)
        if out is None:
            raise HTTPException(422, "не нашёл этот текст в слайде (в нём есть разметка?)")
        first = not (folder / "manual-edits.json").exists()
        if first:  # База не удаляется: до первой правки сохраняем слайды как версию
            snap = folder / f"old-before-live-edit-{time.strftime('%Y%m%d-%H%M%S')}"
            snap.mkdir()
            shutil.copytree(folder / "html", snap / "html")
            shutil.copytree(folder / "png", snap / "png")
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
        (folder / "src/text-overrides.json").write_text(json.dumps(ov, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        log = edits(folder)
        log.append({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "slide": num, "from": cur, "to": new})
        (folder / "manual-edits.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"changed": True, "edits": len(log)}
