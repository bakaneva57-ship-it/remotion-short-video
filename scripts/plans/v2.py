"""План ролика «Вторая» (30.10.2026): ИИ-агенты решают конфликт «клод с клодом» + идея стартапа. Голубые плашки под небо.

Исходник: Монтаж-обмен/входящие/Вторая /IMG_9134.MOV (96 с, один монолог) → data/v2/edits.json → public/v2/v2-final.mp4.
Время плана = время итогового ролика (слова public/v2/v2-words.json). Запуск: .venv/bin/python -I scripts/plans/v2.py
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
from plan_tools import split_plates, write  # noqa: E402

Y = "v2/"
SN = "nata/sfx/"
SB = "b1/sfx/"
END = 90.85
BLUE = "#5C9EE6"  # под небо на видео (небо ≈ #6B9AD7 вверху, светлее к горизонту)

FIX = [(r"\bи агент\b", "ИИ агент"), (r"чаt GPT", "чат GPT"), (r"\bклодами\b", "Claude"), (r"\bклодом\b", "Claude"), (r"\bклодами\b", "Claude"),
       (r"\bдвумя клодами\b", "двумя Claude"), (r"\bего клодом, например, и моим клодом\b", "его Claude, например, и моим Claude"), (r"\bч сработает\b", "что сработает"),
       (r"сообщеение", "сообщение"), (r"\bты меня не поняла\b", "ты меня не поняла")]

words = json.loads(Path("public/v2/v2-words.json").read_text())
phrases, cur, st = [], [], None
for w in words:
    t = w["text"].strip()
    st = w["startMs"] / 1000 if st is None else st
    cur.append(t)
    if t.endswith((".", "?", "!")) or len(cur) >= 14:
        text = " ".join(cur)
        for a, b in FIX:
            text = re.sub(a, b, text)
        phrases.append({"from": round(st, 3), "to": round(w["endMs"] / 1000 + 0.05, 3), "place": "body", "plates": [{"text": text, "at": round(st, 3)}]})
        cur, st = [], None
if cur:
    phrases.append({"from": round(st, 3), "to": END, "place": "body", "plates": [{"text": " ".join(cur), "at": round(st, 3)}]})
for a, b in zip(phrases, phrases[1:]):
    a["to"] = min(a["to"], round(b["from"] - 0.02, 3))
phrases[-1]["to"] = END


def win(a, b, rotate=0, **kw):
    return {"from": a, "to": b, "box": {"left": 0, "top": 0, "width": 1, "height": 1}, "rotate": rotate, "auto": kw.pop("auto", {}), **kw}


windows = [
    # хук 0–5 с: одна цепляющая картинка из интернета («ChatGPT думает») + заголовок
    {"from": 0.1, "to": 5.0, "hook": True, "box": {"left": 300, "top": 1060, "width": 480, "height": 480}, "rotate": 2, "src": Y + "m-chatgpt.mp4", "loopFrames": 120, "text": "paper", "sfx": SN + "shutter.mp3"},
    win(5.3, 10.5, -2, src=Y + "s-20961.mp4"),  # отвечает ваш ИИ-агент
    win(17.6, 22.2, 2, src=Y + "s-25575.mp4"),  # обижаются; клиент перегнул палку
    win(27.0, 31.6, -2, src=Y + "s-15716.mp4"),  # рабочие отношения, что можно говорить
    win(36.8, 41.4, 2, src=Y + "s-25589.mp4"),  # эмоциональные движухи
    win(46.2, 50.8, -2, src=Y + "s-12877.mp4"),  # как это решить
    win(52.6, 57.4, -2, src=Y + "s-22977.mp4", sfx=SB + "click.mp3"),  # третья сторона, агент вместо человека
    win(63.0, 67.6, 2, src=Y + "m-robottype.mp4", loopFrames=120),  # два Claude, чат GPT
    win(72.3, 77.2, 2, src=Y + "s-11912.mp4"),  # стартап
    win(77.5, 82.3, -2, src=Y + "s-21921.mp4"),  # агент между Claude и Claude
    win(84.8, 89.8, 2, src=Y + "s-23115.mp4"),  # консенсус, договорились
]

TITLE = {"text": "За вас отвечает ИИ-агент?", "from": 0.1, "to": 3.1, "fun": True}

plan = {"video": "v2/v2-final.mp4", "faces": "public/v2/v2-faces.json", "end": END, "phrases": phrases, "inserts": [], "windows": windows,
        "punches": [], "sfx": [], "title": TITLE, "noSettle": True, "theme": {"main": BLUE}}
split_plates(plan, "public/v2/v2-words.json")
write(plan, "src/nata/v2-plan.json")
