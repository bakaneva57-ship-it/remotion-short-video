"""Цифры выложенной карусели: связь карусели с постом Instagram и три замера — 1-й, 3-й, 7-й день (её решение 18.11).

Связь хранится в projects/<проект>/carousels/<NN-имя>/published.json:
{"account", "media_id", "permalink", "posted", "measures": [{"label", "day", "time", "metrics"}]}.
Каждый замер ещё пишется в Базу (analysis.done kind insights на asset:instagram:<id>). Только чтение API, ничего не публикует.
Запуск по расписанию: tools/carousel_stats.py (служба Mac раз в час, замер делается, только когда срок наступил).
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .storage import atomic_text, serialized
from . import events as E
from . import insta

DAYS = (1, 3, 7)


def _file(folder: Path) -> Path:
    return folder / "published.json"


def read(folder: Path) -> dict[str, Any] | None:
    f = _file(folder)
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None


def _write(folder: Path, data: dict[str, Any]) -> None:
    atomic_text(_file(folder), json.dumps(data, ensure_ascii=False, indent=2))


@contextmanager
def _with_account(account: str):
    token = insta.ACCOUNT_OVERRIDE.set(account)
    try:
        yield
    finally:
        insta.ACCOUNT_OVERRIDE.reset(token)


def _parse(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z")


@serialized(lambda folder, *args, **kwargs: _file(folder))
def link(folder: Path, permalink: str, account: str = "dadaria_ai") -> dict[str, Any]:
    """Найти пост по ссылке среди последних 50 публикаций аккаунта и связать с каруселью."""
    key = permalink.split("?")[0].rstrip("/")
    with _with_account(account):
        post = next((m for m in insta.media(50) if (m.get("permalink") or "").rstrip("/") == key), None)
    if post is None:
        raise insta.InstaError(f"пост {key} не найден среди последних 50 публикаций @{account}")
    old = read(folder) or {}
    data = {"account": account, "media_id": post["id"], "permalink": post.get("permalink"), "posted": post.get("timestamp"),
            "measures": old.get("measures", []) if old.get("media_id") == post["id"] else []}
    _write(folder, data)
    return data


@serialized(lambda folder, *args, **kwargs: _file(folder))
def measure(folder: Path, label: str = "", day: int | None = None) -> dict[str, Any]:
    data = read(folder)
    if not data:
        raise insta.InstaError("карусель не связана с постом")
    if day is not None and (previous := next((row for row in data["measures"] if row.get("day") == day), None)) is not None:
        return previous
    with _with_account(data["account"]):
        metrics = insta.insights(data["media_id"])
    now = datetime.now(timezone.utc)
    hours = (now - _parse(data["posted"])).total_seconds() / 3600
    row = {"label": label or f"{round(hours)} ч", "day": day, "time": now.isoformat(timespec="seconds"), "metrics": metrics}
    data["measures"].append(row)
    _write(folder, data)
    E.emit("analysis.done", f"asset:instagram:{data['media_id']}", {
        "kind": "insights", "permalink": data["permalink"], "posted": data["posted"], "carousel": folder.name,
        "label": row["label"], "metrics": metrics}, actor="script:carousel_stats", source="Instagram API")
    return row


def due(folder: Path, now: datetime | None = None) -> list[int]:
    data = read(folder)
    if not data:
        return []
    now = now or datetime.now(timezone.utc)
    done = {m.get("day") for m in data.get("measures", [])}
    posted = _parse(data["posted"])
    return [d for d in DAYS if d not in done and now >= posted + timedelta(days=d)]


def run_due(folders: list[Path]) -> list[str]:
    """Сделать все наступившие замеры (пропущенный срок догоняется, а не теряется)."""
    out = []
    for f in folders:
        for d in due(f):
            row = measure(f, label=f"{d}-й день", day=d)
            out.append(f"{f.name}: {row['label']} — {row['metrics']}")
    return out
