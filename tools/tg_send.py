#!/usr/bin/env python3
"""Отправить сообщение в Telegram-бот завода: tools/tg_send.py "текст" (HTML можно)."""
import sys, urllib.request, urllib.parse, pathlib
C = pathlib.Path.home() / ".config/factory"
tok = (C / "tg_token").read_text().strip(); chat = (C / "tg_chat").read_text().strip()
t = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage",
    urllib.parse.urlencode({"chat_id": chat, "parse_mode": "HTML", "text": t[:4000]}).encode(), timeout=15)
