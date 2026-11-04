"""Скачивание ролика по ссылке (yt-dlp) с раскладкой по дверям и записью в Базу.

Референс (чужой ролик для разбора стиля) → library/refs/<площадка>/<автор>/<ГГГГ-ММ-ДД>_<id>/video.mp4 + info.json + thumb.jpg
Исходник проекта → projects/<проект>/media/source/<ГГГГ-ММ-ДД>_<id>/...
Повтор той же ссылки не качается (проверка по Базе и по папке). YouTube требует Deno (грабли 28.10.2026: tools/bin).
Скачанное — только для разбора внутри фермы, не для перезалива. Архитектура: knowledge/architecture/base-v0.1.md §5.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

from . import events as E
from .importers import slug
from .paths import ENGINE, FACTORY, LIBRARY, PROJECTS

YTDLP = ENGINE / ".venv" / "bin" / "yt-dlp"
DENO_DIR = ENGINE / "tools" / "bin"
FORMAT = "bv*[height<=1920][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b"


class FetchError(RuntimeError):
    pass


def _run(args: list[str], youtube: bool) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    if youtube:
        env["PATH"] = f"{DENO_DIR}:{env['PATH']}"
        args = args[:1] + ["--js-runtimes", "deno", "--remote-components", "ejs:github"] + args[1:]
    return subprocess.run(args, capture_output=True, text=True, env=env)


def probe(url: str, cookies_from: str | None = None) -> dict[str, Any]:
    youtube = bool(re.search(r"youtu\.?be", url))
    args = [str(YTDLP), "--dump-json", "--no-download", "--no-playlist", url]
    if cookies_from:
        args[1:1] = ["--cookies-from-browser", cookies_from]
    r = _run(args, youtube)
    if r.returncode != 0:
        raise FetchError(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "yt-dlp: ошибка")
    return json.loads(r.stdout.splitlines()[0])


def target_dir(info: dict[str, Any], as_: str, project: str | None) -> tuple[Path, str, str, str]:
    platform = (info.get("extractor_key") or info.get("extractor") or "unknown").lower()
    # ник автора: у TikTok числовой uploader_id, ник лежит в uploader; у YouTube ник (@...) в uploader_id
    cands = [info.get("uploader_id"), info.get("uploader"), info.get("channel")]
    nick = next((c for c in cands if c and not str(c).isdigit()), None) or "unknown"
    author = slug(str(nick).lstrip("@"), 40)
    date = info.get("upload_date") or "00000000"
    leaf = f"{date[:4]}-{date[4:6]}-{date[6:]}_{slug(str(info['id']), 40)}"
    if as_ == "source":
        if not project:
            raise FetchError("для исходника нужен --project")
        return PROJECTS / project / "media" / "source" / leaf, platform, author, leaf
    return LIBRARY / "refs" / platform / author / leaf, platform, author, leaf


def already(url: str, vid: str) -> str | None:
    for ev, _, _ in E.iter_events():
        if ev["type"] in ("reference.added", "source.added") and (ev["data"].get("url") == url or ev["data"].get("video_id") == vid):
            return ev["subject"]
    return None


def fetch(url: str, *, as_: str = "ref", style: str | None = None, project: str | None = None,
          cookies_from: str | None = None, dry_run: bool = False) -> dict[str, Any]:
    info = probe(url, cookies_from)
    folder, platform, author, leaf = target_dir(info, as_, project)
    vid = str(info["id"])
    subject = f"ref:{platform}:{author}:{slug(vid, 40)}" if as_ == "ref" else f"asset:{folder.relative_to(FACTORY)}/video.mp4"
    result: dict[str, Any] = {"url": url, "platform": platform, "author": author, "title": info.get("title"),
                              "duration": info.get("duration"), "folder": str(folder.relative_to(FACTORY)), "subject": subject}
    seen = already(url, vid)
    if seen or (folder / "video.mp4").exists():
        result["skipped"] = f"уже есть: {seen or folder}"
        return result
    if dry_run:
        result["dry_run"] = True
        return result
    folder.mkdir(parents=True, exist_ok=True)
    args = [str(YTDLP), "--no-playlist", "-f", FORMAT, "--merge-output-format", "mp4",
            "-o", str(folder / "video.%(ext)s"), "-o", f"infojson:{folder / 'info'}", "-o", f"thumbnail:{folder / 'thumb'}",
            "--write-info-json", "--write-thumbnail", "--convert-thumbnails", "jpg", url]
    if cookies_from:
        args[1:1] = ["--cookies-from-browser", cookies_from]
    r = _run(args, bool(re.search(r"youtu\.?be", url)))
    if r.returncode != 0 or not (folder / "video.mp4").exists():
        raise FetchError((r.stderr.strip().splitlines() or ["yt-dlp: файл не появился"])[-1])
    rel = str((folder / "video.mp4").relative_to(FACTORY))
    common = {"path": rel, "url": url, "video_id": vid, "title": info.get("title"), "duration": info.get("duration"),
              "info": str((folder / "info.info.json").relative_to(FACTORY))}
    if as_ == "ref":
        e = E.emit("reference.added", subject, {**common, "platform": platform, "author": author},
                   actor="script:factory fetch", refs=[style] if style else None, source=url)
    else:
        e = E.emit("source.added", subject, {**common, "project": f"project:{project}"},
                   actor="script:factory fetch", source=url)
    result["event"] = e["id"]
    result["path"] = rel
    return result
