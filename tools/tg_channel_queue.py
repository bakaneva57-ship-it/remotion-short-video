#!/usr/bin/env python3
"""Очередь нового TG-канала. Диспетчер проверяет её каждые 30 минут."""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from factory.storage import atomic_text, file_lock

QUEUE = ROOT / "knowledge/tg-channel.json"
CONFIG = Path.home() / ".config/factory"
TZ = ZoneInfo("Asia/Ho_Chi_Minh")
DAYS = {1, 3, 5, 6}  # вт, чт, сб, вс


def save(data: dict) -> None:
    atomic_text(QUEUE, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def send(token: str, chat_id: str, text: str) -> int:
    payload = urlencode({"chat_id": chat_id, "text": text}).encode()
    with urlopen(f"https://api.telegram.org/bot{token}/sendMessage", payload, timeout=15) as response:
        result = json.load(response)
    if not result.get("ok"):
        raise RuntimeError("Telegram не подтвердил отправку")
    return result["result"]["message_id"]


def publish_next(now: datetime) -> int:
    with file_lock(QUEUE):
        data = json.loads(QUEUE.read_text())
        try:
            chat_id = (CONFIG / "tg_channel").read_text().strip()
        except FileNotFoundError:
            print("Канал не подключён")
            return 0
        if not re.fullmatch(r"-100[0-9]+", chat_id):
            print("Канал не подключён: нужен числовой ID канала")
            return 0
        if data.get("enabled") is not True or now.weekday() not in DAYS or now.hour != 12:
            return 0

        today = now.date().isoformat()
        if data.get("attempted_on") == today:
            return 0
        if data.get("pending_post"):
            print("Сверь результат предыдущей попытки отправки в канале")
            return 1

        post = next((p for p in data["posts"] if p["status"] == "approved"), None)
        if post is None:
            return 0
        text = post["text"]
        if not 0 < len(text.strip()) <= 4096:
            print("Текст одобренного поста должен содержать 1–4096 знаков")
            return 1
        try:
            token = (CONFIG / "tg_token").read_text().strip()
            if not token:
                raise ValueError("empty token")
        except (OSError, ValueError):
            print("Токен бота недоступен")
            return 1

        # После неопределённого ответа Telegram повтор может создать дубль.
        data.update(attempted_on=today, pending_post=post["id"])
        save(data)
        try:
            message_id = send(token, chat_id, text)
        except Exception as exc:
            print(f"Отправка не подтверждена ({type(exc).__name__}). Сверь пост в канале.")
            return 1
        post.update(status="published", published_at=now.isoformat(), telegram_message_id=message_id)
        data.pop("pending_post")
        save(data)
        print(f"Опубликовано: {post['id']}")
        return 0


if __name__ == "__main__":
    raise SystemExit(publish_next(datetime.now(TZ)))
