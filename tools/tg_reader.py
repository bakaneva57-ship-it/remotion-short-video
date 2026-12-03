#!/usr/bin/env python3
"""Читатель Telegram (её «давай» 25.11): ОТДЕЛЬНЫЙ свободный аккаунт, только чтение.
login  — один раз, она сама вводит код;  check — проверка входа;  fetch <канал> [N] — последние посты.
Запуск: ~/.config/factory/tgvenv/bin/python tools/tg_reader.py ..."""
import sys, pathlib, json
from telethon.sync import TelegramClient
C = pathlib.Path.home() / ".config/factory"
cfg = dict(l.split("=", 1) for l in (C / "tg_reader").read_text().split() if "=" in l)
client = TelegramClient(str(C / "tg_reader_session"), int(cfg["api_id"]), cfg["api_hash"])
cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
if cmd == "login":
    client.start()  # спросит номер и код в Терминале
    me = client.get_me(); print("вошла:", me.first_name, "(@%s)" % me.username)
else:
    client.connect()
    if not client.is_user_authorized():
        print("не вошли — запусти login"); sys.exit(1)
    if cmd == "check":
        me = client.get_me(); print("работает:", me.first_name)
    elif cmd == "fetch":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        for m in client.iter_messages(sys.argv[2], limit=n):
            print(json.dumps({"id": m.id, "date": m.date.isoformat(), "views": m.views, "fwd": m.forwards,
                              "text": (m.message or "")[:500]}, ensure_ascii=False))
    elif cmd == "comments":  # 27.11: комментарии под постом — tg_reader.py comments <канал> <id поста> [N]
        n = int(sys.argv[4]) if len(sys.argv) > 4 else 100
        for m in client.iter_messages(sys.argv[2], reply_to=int(sys.argv[3]), limit=n):
            print(json.dumps({"id": m.id, "date": m.date.isoformat(), "text": (m.message or "")[:1000]}, ensure_ascii=False))
    client.disconnect()
