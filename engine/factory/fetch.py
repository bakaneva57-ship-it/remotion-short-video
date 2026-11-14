"""Скачивание ролика по ссылке с раскладкой по дверям и записью в Базу.

Референс (чужой ролик для разбора стиля) → library/refs/<площадка>/<автор>/<ГГГГ-ММ-ДД>_<id>/video.mp4 + info.info.json + thumb.jpg
Исходник проекта → projects/<проект>/media/source/<ГГГГ-ММ-ДД>_<id>/...
Поставщики: yt-dlp (YouTube — с Deno, грабли 28.10.2026; TikTok и др.) и Apify (Instagram, платно, только с «да»:
knowledge/research/2026-11-04-apify-instagram.md). Повтор того же файла/ссылки не качается (личность рефа — в events.py).
Скачанное — только для разбора внутри фермы, не для перезалива. Архитектура: knowledge/architecture/base-v0.1.md §5.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

from . import events as E
from .paths import ENGINE, LIBRARY, PROJECTS
from .util import LONG_VIDEO_S, rel, slug, secret

YTDLP = ENGINE / ".venv" / "bin" / "yt-dlp"
DENO_DIR = ENGINE / "tools" / "bin"
FORMAT = "bv*[height<=1920][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b"
# длинное горизонтальное (вкладка YouTube): нужны приёмы монтажа, а не качество — ≤ 720p
FORMAT_LONG = "bv*[height<=720][ext=mp4][vcodec^=avc1]+ba[ext=m4a]/b[height<=720][ext=mp4][vcodec^=avc1]/bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]/bv*[height<=720]+ba/b[height<=720]/b"
SUB_LANGS = "ru,ru-orig,en,en-orig"  # свои или автосубтитры YouTube вместо GigaAM: бесплатно и без памяти Mac
SHELVES = ("youtube",)  # полки Студии (не стили): куда складываются рефы
APIFY_ACTOR = "seemuapps~instagram-video-downloader"
APIFY_COST_USD = 0.005  # ориентир за один ролик по карточке актора


class FetchError(RuntimeError):
    pass


class SpendRequired(FetchError):
    """Нужен «да» на трату: команда выходит с кодом 3 и ничего не тратит."""


class YtDlp:
    """yt-dlp: читает данные ролика и качает видео, описание и обложку в папку."""

    def __init__(self, cookies_from: str | None = None):
        self.cookies_from = cookies_from

    def _run(self, args: list[str], url: str) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        extra = ["--cookies-from-browser", self.cookies_from] if self.cookies_from else []
        if re.search(r"youtu\.?be", url):
            env["PATH"] = f"{DENO_DIR}:{env['PATH']}"
            extra += ["--js-runtimes", "deno", "--remote-components", "ejs:github"]
        r = subprocess.run([str(YTDLP), *extra, "--no-playlist", *args, url], capture_output=True, text=True, env=env)
        if r.returncode != 0:
            raise FetchError((r.stderr.strip().splitlines() or ["yt-dlp: ошибка"])[-1])
        return r

    def probe(self, url: str, dry_run: bool) -> dict[str, Any]:
        return json.loads(self._run(["--dump-json", "--no-download"], url).stdout.splitlines()[0])

    def download(self, url: str, info: dict[str, Any], folder: Path) -> None:
        long = (info.get("duration") or 0) > LONG_VIDEO_S
        self._run(["-f", FORMAT_LONG if long else FORMAT, "--merge-output-format", "mp4", "-o", str(folder / "video.%(ext)s"),
                   "-o", f"infojson:{folder / 'info'}", "-o", f"thumbnail:{folder / 'thumb'}",
                   "--write-info-json", "--write-thumbnail", "--convert-thumbnails", "jpg"], url)
        if long and re.search(r"youtu\.?be", url):
            try:  # отдельным вызовом: YouTube часто отвечает 429 на субтитры — видео от этого не должно пропасть
                self._run(["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", SUB_LANGS,
                           "--sub-format", "vtt", "-o", f"subtitle:{folder / 'subs'}"], url)
            except FetchError:
                pass


class ApifyInstagram:
    """Instagram через Apify-актор (платно): данные + прямая ссылка CDN, которая живёт часы — качаем сразу."""

    def __init__(self, approve_spend: bool):
        self.approve_spend = approve_spend

    def probe(self, url: str, dry_run: bool) -> dict[str, Any]:
        if dry_run:  # без трат: данные придут только при настоящем скачивании
            return {"extractor_key": "instagram", "uploader": "unknown", "id": url.rstrip("/").split("/")[-1],
                    "title": "(пробный запуск: данные придут от Apify)"}
        token = secret("APIFY_TOKEN")
        if not token:
            raise FetchError("нет ключа Apify: ни APIFY_TOKEN в окружении, ни записи content-factory-apify в Связке ключей")
        if not self.approve_spend:
            raise SpendRequired(f"Instagram через Apify стоит ≈ ${APIFY_COST_USD} за ролик — повторите с --approve-spend")
        spend = {"service": "apify", "amount": APIFY_COST_USD, "unit": "usd", "url": url}
        E.emit("spend.approved", "job:fetch-instagram", spend, actor="user")
        req = urllib.request.Request(
            f"https://api.apify.com/v2/acts/{APIFY_ACTOR}/run-sync-get-dataset-items?token={token}",
            data=json.dumps({"postUrls": [url], "saveFiles": False}).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:  # noqa: S310 — фиксированный адрес Apify
            items = json.loads(r.read())
        E.emit("spend.made", "job:fetch-instagram", {**spend, "items": len(items)}, actor="script:factory fetch")
        if not items or not items[0].get("videoUrl"):
            raise FetchError(f"Apify не вернул видео: {items[0].get('error') if items else 'пустой ответ'}")
        it = items[0]
        taken = str(it.get("takenAt") or "")[:10].replace("-", "")
        return {"extractor_key": "instagram", "id": it.get("shortcode") or it.get("postId"),
                "uploader": it.get("ownerUsername") or it.get("username") or (it.get("owner") or {}).get("username"),
                "upload_date": taken if len(taken) == 8 else None, "title": (it.get("caption") or "")[:200],
                "duration": it.get("videoDuration"), "_raw": it}

    def download(self, url: str, info: dict[str, Any], folder: Path) -> None:
        raw = info["_raw"]
        urllib.request.urlretrieve(raw["videoUrl"], folder / "video.mp4")  # noqa: S310
        if raw.get("thumbnailUrl"):
            urllib.request.urlretrieve(raw["thumbnailUrl"], folder / "thumb.jpg")  # noqa: S310
        (folder / "info.info.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1))


def provider(url: str, cookies_from: str | None, approve_spend: bool) -> YtDlp | ApifyInstagram:
    """Instagram без входа из браузера идёт через Apify, всё остальное — yt-dlp."""
    return ApifyInstagram(approve_spend) if "instagram.com" in url and not cookies_from else YtDlp(cookies_from)


def target_dir(info: dict[str, Any], as_: str, project: str | None) -> tuple[Path, str, str]:
    platform = (info.get("extractor_key") or info.get("extractor") or "unknown").lower()
    # ник автора: у TikTok числовой uploader_id, ник лежит в uploader; у YouTube ник (@...) в uploader_id
    cands = [info.get("uploader_id"), info.get("uploader"), info.get("channel")]
    author = slug(str(next((c for c in cands if c and not str(c).isdigit()), "unknown")).lstrip("@"), 40)
    date = info.get("upload_date") or "00000000"
    leaf = f"{date[:4]}-{date[4:6]}-{date[6:]}_{slug(str(info['id']), 40)}"
    if as_ == "source":
        if not project:
            raise FetchError("для исходника нужен --project")
        return PROJECTS / project / "media" / "source" / leaf, platform, author
    return LIBRARY / "refs" / platform / author / leaf, platform, author


def _link(subject: str, want: list[str]) -> str:
    """Уже скачанный реф привязать к новому стилю или полке: новая запись reference.added поверх прежней (База не
    переписывается). Иначе ролик, добавленный раньше в стиль, молча не попал бы на полку YouTube (code-review 7.11)."""
    old = next((e for e in reversed(E.find("reference.added", subject))), None)
    missing = [r for r in want if r not in (old or {}).get("refs", [])]
    if not old or not missing:
        return ""
    E.emit("reference.added", subject, old["data"], actor="script:factory fetch", refs=[*old.get("refs", []), *missing],
           source=old.get("source"), supersedes=old["id"])
    return f"; добавлен в {', '.join(missing)}"


def fetch(url: str, *, as_: str = "ref", style: str | None = None, project: str | None = None, shelf: str | None = None,
          cookies_from: str | None = None, dry_run: bool = False, approve_spend: bool = False) -> dict[str, Any]:
    if shelf and shelf not in SHELVES:
        raise FetchError(f"нет полки {shelf}; есть: {', '.join(SHELVES)}")
    want = [*([style] if style else []), *([f"shelf:{shelf}"] if shelf else [])]
    if (seen := E.media_subject({"url": url})) and not dry_run:  # до платного вызова: по ссылке уже есть
        return {"url": url, "skipped": f"уже есть: {seen}{_link(seen, want)}", "platform": seen.split(":")[1],
                "author": seen.split(":")[2], "folder": "", "subject": seen}
    prov = provider(url, cookies_from, approve_spend)
    info = prov.probe(url, dry_run)
    folder, platform, author = target_dir(info, as_, project)
    video = folder / "video.mp4"
    vid = str(info["id"])
    subject = f"ref:{platform}:{author}:{slug(vid, 40)}" if as_ == "ref" else f"asset:{rel(video)}"
    result: dict[str, Any] = {"url": url, "platform": platform, "author": author, "title": info.get("title"),
                              "duration": info.get("duration"), "folder": rel(folder), "subject": subject}
    seen = E.media_subject({"path": rel(video), "url": url, "video_id": vid})
    if seen or video.exists():
        return {**result, "skipped": f"уже есть: {seen or folder}{_link(seen or subject, want)}"}
    if dry_run:
        return {**result, "dry_run": True}
    folder.mkdir(parents=True, exist_ok=True)
    prov.download(url, info, folder)
    if not video.exists():
        raise FetchError("файл видео не появился")
    data = {"path": rel(video), "url": url, "video_id": vid, "title": info.get("title"), "duration": info.get("duration"),
            "info": rel(folder / "info.info.json")}
    if as_ == "ref":
        e = E.emit("reference.added", subject, {**data, "platform": platform, "author": author},
                   actor="script:factory fetch", refs=want or None, source=url)
    else:
        e = E.emit("source.added", subject, {**data, "project": f"project:{project}"}, actor="script:factory fetch", source=url)
    return {**result, "event": e["id"], "path": data["path"]}
