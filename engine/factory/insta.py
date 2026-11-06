"""Статистика своих Reels через официальный Instagram API (вход через Instagram, только чтение) → База.

Исследование и риски: knowledge/research/2026-11-06-instagram-api.md. Токен — только в Связке ключей macOS
(content-factory-instagram), положить: `security add-generic-password -U -s content-factory-instagram -a instagram -w`
(спросит значение, в файлы и историю команд токен не попадает). Разрешения: instagram_business_basic +
instagram_business_manage_insights. Ничего не публикует, не лайкает, не подписывается.
Цифры роликов → analysis.done (kind insights) на asset:instagram:<id медиа>; повторный сбор — новое событие (динамика).
"""
from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from . import events as E
from .util import secret

HOST = "https://graph.instagram.com"
SERVICE = "content-factory-instagram"
# метрики Reels (reference/instagram-media/insights, 2026): часть «в разработке» — запрашиваем по одной, пустые пропускаем
REELS_METRICS = ["views", "reach", "saved", "shares", "likes", "comments", "total_interactions", "ig_reels_avg_watch_time",
                 "ig_reels_video_view_total_time", "reels_skip_rate"]
MEDIA_FIELDS = "id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count,thumbnail_url"


class InstaError(RuntimeError):
    pass


def _token() -> str:
    t = secret("INSTAGRAM_TOKEN")
    if not t:
        raise InstaError("нет токена Instagram в Связке ключей: security add-generic-password -U -s content-factory-instagram "
                         "-a instagram -w  (вставить токен из кабинета Meta)")
    return t


def _get(path: str, **params: Any) -> dict[str, Any]:
    q = urllib.parse.urlencode({**params, "access_token": _token()})
    url = path if path.startswith("http") else f"{HOST}/{path.lstrip('/')}?{q}"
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
    return _get("me", fields="user_id,username,account_type,media_count")


def media(limit: int = 50) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    page = _get("me/media", fields=MEDIA_FIELDS, limit=min(limit, 50))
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
    """Продлить долгий токен ещё на 60 дней (делать раз в месяц) и положить новый в Связку ключей."""
    r = _get("refresh_access_token", grant_type="ig_refresh_token")
    new = r.get("access_token")
    if not new:
        raise InstaError(f"продление не удалось: {r}")
    subprocess.run(["security", "add-generic-password", "-U", "-s", SERVICE, "-a", "instagram", "-w", new], check=True,
                   capture_output=True)
    return f"токен продлён на {int(r.get('expires_in', 0)) // 86400} дн."
