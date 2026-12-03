"""Статистика своих Reels через официальный Instagram API (Unified login, graph.facebook.com, только чтение) → База.

С 16.11.2026: Meta перевела новые приложения на Unified login — ключи EAA, хост graph.facebook.com, запросы к IG user ID.
Ключ и ID — в .env дома (вне git): INSTAGRAM_TOKEN, INSTAGRAM_USER_ID, INSTAGRAM_APP_ID; получить — tools/insta_login.py.
Нужны права instagram_basic + instagram_manage_insights (+ pages_show_list, pages_read_engagement).
Исследование: knowledge/research/2026-11-16-instagram-api-охваты-автопостинг.md. Ничего не публикует, не лайкает.
Цифры роликов → analysis.done (kind insights) на asset:instagram:<id медиа>; повторный сбор — новое событие (динамика).
"""
from __future__ import annotations

import json
import os
from contextvars import ContextVar
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from . import events as E
from .util import secret

HOST = "https://graph.facebook.com/v21.0"
ROOT = Path(__file__).resolve().parents[2]
# метрики Reels (reference/instagram-media/insights, 2026): часть «в разработке» — запрашиваем по одной, пустые пропускаем
REELS_METRICS = ["views", "reach", "saved", "shares", "likes", "comments", "total_interactions", "ig_reels_avg_watch_time",
                 "ig_reels_video_view_total_time", "reels_skip_rate"]
MEDIA_FIELDS = "id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count,thumbnail_url"


class InstaError(RuntimeError):
    pass


ACCOUNT_OVERRIDE: ContextVar[str | None] = ContextVar("instagram_account", default=None)


def _env(name: str) -> str | None:
    """Значение из окружения или из .env в корне дома (ключ на экран не выводится).
    INSTAGRAM_ACCOUNT=<ник> берёт ключ второго аккаунта: INSTAGRAM_TOKEN__<ник>, INSTAGRAM_USER_ID__<ник>."""
    acc = ACCOUNT_OVERRIDE.get()
    if acc is None:
        acc = os.environ.get("INSTAGRAM_ACCOUNT")
    if acc and name in ("INSTAGRAM_TOKEN", "INSTAGRAM_USER_ID"):
        name = f"{name}__{acc}"
    if os.environ.get(name):
        return os.environ[name]
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() == name:
                return v.strip() or None
    return secret(name)


def _token() -> str:
    t = _env("INSTAGRAM_TOKEN")
    if not t:
        raise InstaError("нет ключа Instagram в .env: запустите python3 tools/insta_login.py")
    return t


def _uid() -> str:
    u = _env("INSTAGRAM_USER_ID")
    if not u:
        raise InstaError("нет INSTAGRAM_USER_ID в .env: запустите python3 tools/insta_login.py")
    return u


def _get(path: str, **params: Any) -> dict[str, Any]:
    tok = _token()
    q = urllib.parse.urlencode({**params, "access_token": tok})
    host = "https://graph.instagram.com/v21.0" if tok.startswith("IG") else HOST  # ключ входа через Instagram (18.11)
    url = path if path.startswith("http") else f"{host}/{path.lstrip('/')}?{q}"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            msg = json.loads(body)["error"]["message"]
        except (ValueError, KeyError):
            msg = body[:300]
        raise InstaError(f"Instagram API {e.code}: {msg}") from None


def me() -> dict[str, Any]:
    return _get(_uid(), fields="id,username,name,media_count,followers_count")


def media(limit: int = 50) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    page = _get(f"{_uid()}/media", fields=MEDIA_FIELDS, limit=min(limit, 50))
    while True:
        out += page.get("data", [])
        nxt = page.get("paging", {}).get("next")
        if len(out) >= limit or not nxt:
            return out[:limit]
        page = _get(nxt)


def insights(media_id: str) -> dict[str, Any]:
    """Метрики ролика; метрика, которой у ролика нет (или она «в разработке»), пропускается, а не роняет весь сбор."""
    got: dict[str, Any] = {}
    for m in REELS_METRICS:
        try:
            for row in _get(f"{media_id}/insights", metric=m).get("data", []):
                vals = row.get("values") or [{}]
                got[row["name"]] = row.get("total_value", {}).get("value", vals[0].get("value"))
        except InstaError:
            continue
    return got


def pull(limit: int = 30) -> list[dict[str, Any]]:
    """Собрать цифры последних роликов в Базу. Возвращает строки для отчёта."""
    rows = []
    for m in media(limit):
        if m.get("media_product_type") != "REELS" and m.get("media_type") != "VIDEO":
            continue
        data = insights(m["id"])
        ev = E.emit("analysis.done", f"asset:instagram:{m['id']}", {
            "kind": "insights", "permalink": m.get("permalink"), "posted": m.get("timestamp"),
            "caption": (m.get("caption") or "")[:300], "metrics": data}, actor="script:factory insta", source="Instagram API")
        rows.append({"event": ev["id"], "permalink": m.get("permalink"), "posted": m.get("timestamp"), **data})
    return rows


def refresh() -> str:
    """Долгий ключ Unified login продлевается только новым входом: python3 tools/insta_login.py (раз в ~50 дней)."""
    raise InstaError("продление — заново войти: python3 tools/insta_login.py (нужен секрет приложения, вводится скрыто)")
