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
APIFY_ACTOR = "seemuapps~instagram-video-downloader"  # выбор: knowledge/research/2026-11-04-apify-instagram.md
APIFY_COST_USD = 0.005  # ориентир за один ролик по карточке актора
DENO_DIR = ENGINE / "tools" / "bin"
FORMAT = "bv*[height<=1920][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b"


class FetchError(RuntimeError):
    pass


class SpendRequired(FetchError):
    """Нужен «да» на трату: команда выходит с кодом 3 и ничего не тратит."""


def is_instagram(url: str) -> bool:
    return "instagram.com" in url


def apify_probe(url: str, approve_spend: bool) -> dict[str, Any]:
    """Instagram через Apify (платно): возвращает данные в виде, похожем на ответ yt-dlp, + прямую ссылку на видео."""
    import urllib.request
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        raise FetchError("нет APIFY_TOKEN в окружении (ключ Apify: Settings → Integrations → API token)")
    if not approve_spend:
        raise SpendRequired(f"Instagram через Apify стоит ≈ ${APIFY_COST_USD} за ролик — повторите с --approve-spend")
    E.emit("spend.approved", "job:fetch-instagram", {"service": "apify", "amount": APIFY_COST_USD, "unit": "usd", "url": url},
           actor="user")
    req = urllib.request.Request(
        f"https://api.apify.com/v2/acts/{APIFY_ACTOR}/run-sync-get-dataset-items?token={token}",
        data=json.dumps({"postUrls": [url], "saveFiles": False}).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:  # noqa: S310 — фиксированный адрес Apify
        items = json.loads(r.read())
    E.emit("spend.made", "job:fetch-instagram", {"service": "apify", "amount": APIFY_COST_USD, "unit": "usd",
                                                 "items": len(items), "url": url}, actor="script:factory fetch")
    if not items or not items[0].get("videoUrl"):
        raise FetchError(f"Apify не вернул видео: {(items[0].get('error') if items else 'пустой ответ')}")
    it = items[0]
    owner = it.get("ownerUsername") or it.get("username") or (it.get("owner") or {}).get("username") or "unknown"
    taken = str(it.get("takenAt") or "")[:10].replace("-", "")
    return {"extractor_key": "instagram", "uploader": owner, "id": it.get("shortcode") or it.get("postId"),
            "upload_date": taken if len(taken) == 8 else None, "title": (it.get("caption") or "")[:200],
            "duration": it.get("videoDuration"), "_video_url": it["videoUrl"], "_thumb_url": it.get("thumbnailUrl"), "_raw": it}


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
          cookies_from: str | None = None, dry_run: bool = False, approve_spend: bool = False) -> dict[str, Any]:
    via_apify = is_instagram(url) and not cookies_from
    info = apify_probe(url, approve_spend) if via_apify and not dry_run else probe(url, cookies_from) if not via_apify else \
        {"extractor_key": "instagram", "uploader": "?", "id": url.rstrip("/").split("/")[-1], "upload_date": None,
         "title": "(пробный запуск: данные придут от Apify)", "duration": None}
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
    if via_apify:  # ссылка Instagram CDN живёт часы — качаем сразу
        import urllib.request
        urllib.request.urlretrieve(info["_video_url"], folder / "video.mp4")  # noqa: S310
        if info.get("_thumb_url"):
            urllib.request.urlretrieve(info["_thumb_url"], folder / "thumb.jpg")  # noqa: S310
        (folder / "info.info.json").write_text(json.dumps(info["_raw"], ensure_ascii=False, indent=1))
        return _record(url, info, folder, vid, subject, as_, style, project, platform, author, result)
    args = [str(YTDLP), "--no-playlist", "-f", FORMAT, "--merge-output-format", "mp4",
            "-o", str(folder / "video.%(ext)s"), "-o", f"infojson:{folder / 'info'}", "-o", f"thumbnail:{folder / 'thumb'}",
            "--write-info-json", "--write-thumbnail", "--convert-thumbnails", "jpg", url]
    if cookies_from:
        args[1:1] = ["--cookies-from-browser", cookies_from]
    r = _run(args, bool(re.search(r"youtu\.?be", url)))
    if r.returncode != 0 or not (folder / "video.mp4").exists():
        raise FetchError((r.stderr.strip().splitlines() or ["yt-dlp: файл не появился"])[-1])
    return _record(url, info, folder, vid, subject, as_, style, project, platform, author, result)


def _record(url: str, info: dict[str, Any], folder: Path, vid: str, subject: str, as_: str, style: str | None,
            project: str | None, platform: str, author: str, result: dict[str, Any]) -> dict[str, Any]:
    """Событие о скачанном ролике в Базу."""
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
