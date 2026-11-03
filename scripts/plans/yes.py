"""План ролика «Yes» (30.10.2026): монолог пользователя на скамейке про блокировку Claude Code и технологический разрыв.

Исходник: Монтаж-обмен/входящие/Yes/IMG_9058.MOV → data/yes/edits.json (вырезы повторов) → public/yes/yes-final.mp4 (пауз нет).
Время плана = время итогового ролика (слова public/yes/yes-words.json), пересчёт не нужен. Вставок немного, окнами рядом с ней.
Запуск: .venv/bin/python -I scripts/plans/yes.py
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
from plan_tools import split_plates, write  # noqa: E402

Y = "yes/"
SN = "nata/sfx/"
SB = "b1/sfx/"
END = 118.67

# ошибки расшифровки по смыслу (слушала: «Claude Code», «моей маме», «что думаете»)
FIX = [
    (r"Cl?o?дко?o?t", "Claude Code"), (r"клодкот", "Claude Code"), (r"клодкодмей", "Claude Code. Моей"), (r"колодку", "Claude Code"),
    (r"сНГ", "СНГ"), (r"\bк и и нету\b", "к ИИ и нету"), (r"\bОн это повлияет\b", "Это повлияет"), (r"\bСтрашно,", "Это страшно,"),
    (r"\bБольше я погружаюсь в и, чем\b", "Чем больше я погружаюсь в ИИ, чем"), (r"в вайб-коде, тем ч быстрее", "вайб-кодинг, тем быстрее"),
    (r"айп-койзингом", "вайб-кодингом"), (r"\bишками\b", "ИИшками"), (r"\bишки\b", "ИИшки"), (r"\bтрашно,", "страшно,"),
    (r"\bв и\b", "в ИИ"),
    (r"\bТо думайте\b", "Что думаете"), (r"\.\.\.", ""), (r"\bк ии\b", "к ИИ"),
]

words = json.loads(Path("public/yes/yes-words.json").read_text())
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
    # хук 0–5 с: заголовок + цепляющий мем из интернета («запрос отклонён»)
    {"from": 0.07, "to": 5.2, "hook": True, "box": {"left": 330, "top": 1040, "width": 420, "height": 187}, "rotate": 2, "src": Y + "m-denied.mp4", "text": "paper", "sfx": SN + "womp.mp3"},
    win(8.7, 13.3, -2, src=Y + "s-12741.mp4", sfx=SN + "shutter.mp3"),  # технологическая война
    win(17.0, 21.6, 2, src=Y + "s-12742.mp4"),  # идёт технологическая
    win(25.3, 29.6, 2, src=Y + "s-19165.mp4", sfx=SB + "click.mp3"),  # хлеб и вода
    win(33.2, 38.0, -2, src=Y + "s-12748.mp4"),  # разделение мира на тех, у кого есть доступ к ИИ, и тех, у кого нет
    win(44.4, 49.4, 2, src=Y + "s-47320.mp4"),  # не могут установить
    win(54.8, 58.8, -2, src=Y + "s-28889.mp4", sfx=SB + "click.mp3"),  # тратят время
    win(58.9, 63.0, 2, src=Y + "s-14382.mp4"),  # доисторический век
    win(67.6, 72.3, -2, src=Y + "s-19673.mp4"),  # пропасть между нами
    win(72.5, 77.5, 2, src=Y + "s-23269.mp4"),  # волны миграции
    win(83.0, 87.6, -2, src=Y + "s-14540.mp4"),  # разные планеты
    win(88.0, 92.6, 2, src=Y + "s-32645.mp4"),  # образ мышления
    win(96.0, 100.8, -2, src=Y + "s-221.mp4"),  # начните изучать, смотреть блогеров
    win(108.5, 113.5, 2, src=Y + "s-23282.mp4"),  # объективная технология
    win(113.8, 118.6, -2, src=Y + "s-21607.mp4"),  # быть частью этого мира
]

TITLE = {"text": "Claude Code банят в России", "from": 0.07, "to": 3.07, "fun": True}

plan = {"video": "yes/yes-final.mp4", "faces": "public/yes/yes-faces.json", "end": END, "phrases": phrases, "inserts": [], "windows": windows,
        "punches": [], "sfx": [], "title": TITLE, "noSettle": True}
split_plates(plan, "public/yes/yes-words.json")
write(plan, "src/nata/yes-plan.json")
