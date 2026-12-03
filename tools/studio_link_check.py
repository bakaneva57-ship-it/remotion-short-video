#!/usr/bin/env python3
"""Stop-хук (её правило 13.11 «всё мне смотреть — в Студии», повтор 24.11 «почему это всё ещё нет в коде?»).
Если в последнем ответе Claude отправляет её смотреть файл в папке (~/Movies, ЧИСТОВЫЕ, ЧЕРНОВИКИ) и не даёт страницу Студии —
блокирует ответ: положить материал в Студию «Мне» (tools/factory video draft/ask) и дать ссылку http://127.0.0.1:8765/…"""
import json, re, sys
ev = json.load(sys.stdin)
if ev.get("stop_hook_active") or not ev.get("transcript_path"): sys.exit(0)
last = ""
for line in open(ev["transcript_path"], encoding="utf-8", errors="ignore"):
    try: m = json.loads(line)
    except Exception: continue
    if m.get("type") == "assistant":
        c = m.get("message", {}).get("content", [])
        t = "".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
        if t.strip(): last = t
    elif m.get("type") == "user" and isinstance(m.get("message", {}).get("content"), str):
        last = ""  # новый её вопрос — смотрим только ответ на него
folder = re.search(r"~/Movies|/Movies/|ЧИСТОВЫЕ|ЧЕРНОВИКИ", last)
studio = re.search(r"127\.0\.0\.1:8765|Студи[яиюе]\s*(→|«|>)", last)
if folder and not studio:
    print(json.dumps({"decision": "block", "reason": "Ты отправляешь её смотреть папку. По договорённости всё на её просмотр — только в Студии: "
        "положи ролик в «Мне» (tools/factory video draft или video ask), проверь, что виден (/api/me), и в ответе дай страницу Студии, без путей к папкам."}, ensure_ascii=False))
