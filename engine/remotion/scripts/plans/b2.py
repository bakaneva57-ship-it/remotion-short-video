"""План ролика партии 28.10 №2: «ролик за 700 000 ₽ теперь 0 ₽: система автомонтажа» (стиль «как Ната», автономно по чек-листу).

Время по нарезке (public/b2/b2-cut-words.json); finish() переводит его в итоговый ролик public/b2/b2-final.mp4.
Вставки: свои готовые ролики (Влад, повторы Наты и Курчанова рядом с оригиналами, мульт, «Церковь», черновик партии №1),
интерфейсы кодом (папка «ЛУЧШИЙ МОНТАЖ» с настоящими именами файлов, навыки Remotion, черновики), мем «This is fine».
Мат в подписях со звёздочкой (subtitle-rules). Запуск: .venv/bin/python -I scripts/plans/b2.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
from plan_tools import duration, remap, remap_plan, split_plates, write  # noqa: E402

B = "b2/"
SN = "nata/sfx/"
SB = "b1/sfx/"


def pl(text, at, white=False):
    d = {"text": text, "at": at}
    if white:
        d["white"] = True
    return d


def ph(a, b, plates, accent=None, at=None):
    d = {"from": a, "to": b, "place": "body", "plates": plates}
    if accent:
        d["accent"] = {"lines": accent, "at": at}
    return d


def v(src, at, **kw):
    return {"src": src, "video": True, "at": at, **kw}


def ui(kind, at, lines, times=None, title=None, sfx=None):
    u = {"kind": kind, "lines": lines}
    if times:
        u["times"] = times
    if title:
        u["title"] = title
    d = {"card": "ui", "at": at, "ui": u}
    if sfx:
        d["sfx"] = sfx
    return d


def ins(a, b, layout, *items, **kw):
    return {"from": a, "to": b, "layout": layout, "items": list(items), **kw}


phrases = [
    ph(0.11, 3.25, [pl("ещё полгода назад мы платили около", 0.11)], ["700–1000 ₽"], 1.99),
    ph(3.31, 4.7, [pl("за вот такой ролик", 3.31, True)]),
    ph(4.75, 7.6, [pl("сейчас этот ролик обходится мне ровно в", 4.75)], ["0 ₽"], 6.75),
    ph(7.71, 9.45, [pl("сейчас расскажу как", 7.71, True)]),
    ph(9.54, 11.25, [pl("короче, Claude Code", 9.54)]),
    ph(11.31, 16.45, [pl("я загрузила ему примеры референсов", 11.31), pl("работ наших монтажёров в отдельную папку", 13.79, True)]),
    ph(16.51, 21.45, [pl("загрузила нужные плагины и скиллы", 16.51), pl("и сказала: «проанализируй весь этот объём»", 18.63, True)]),
    ph(21.54, 27.35, [pl("и через множественные итерации и ошибки", 21.54), pl("настроила систему, где он мне такой ролик", 23.70, True)],
       ["выдаёт на автомате"], 26.14),
    ph(27.43, 30.2, [pl("самое прекрасное, мне не нужно", 27.43)], ["ср*ться с монтажёрами"], 28.99),
    ph(30.27, 33.45, [pl("ждать их, знать, что они пр*ёбывают", 30.27), pl("дедлайны и всё такое", 31.91, True)]),
    ph(33.51, 35.0, [pl("у меня есть", 33.51)], ["вечный сотрудник,"], 34.23),
    ph(35.07, 38.3, [pl("который 24/7", 35.07), pl("включён в розетку", 36.31, True)]),
    ph(38.37, 41.95, [pl("и он может повторить", 38.37)], ["стиль монтажа", "любого блогера"], 40.01),
    ph(42.05, 46.0, [pl("например, вот это оригинальный ролик,", 42.05), pl("а вот это я повторила", 44.45, True)]),
    ph(46.09, 47.4, [], ["просто на изи"], 46.09),
    ph(47.49, 49.8, [pl("теперь у меня есть эта связка и система", 47.49)]),
    ph(49.89, 56.6, [pl("вот этот ролик я также повторила для себя", 49.89), pl("и могу использовать любые стили", 52.41, True)]),
    ph(56.75, 59.5, [pl("более того, вот такие ролики", 56.75)], ["анимационные"], 58.83),
    ph(59.59, 65.75, [pl("я тоже научилась делать", 59.59), pl("через копирование чужих стилей", 61.23, True), pl("и добавление чего-то своего", 63.19)]),
    ph(65.83, 70.85, [pl("и сейчас у меня вся эта связка настроена", 65.83), pl("вы скидываете любой ролик и исходники", 68.11, True)]),
    ph(70.91, 72.9, [pl("мы настраиваем систему под вас", 70.91)]),
    ph(72.97, 77.79, [pl("чтобы вы просто кидали свои ролики в Claude Code", 72.97)]),
    ph(77.79, 79.4, [], ["хороший годный", "результат"], 77.79),
    # «читай описание» → надпись, аккаунт не показываем (29.10)
    ph(79.49, 81.0, [pl("как это получить?", 79.49)], ["читай описание"], 80.41),
]

AUTO = {"auto": {}}
PHONE_V = {"auto": {"ar": 9 / 16, "max_h": 640, "min_w": 260}}  # хук: вертикальный результат в плашке телефона


def win(a, b, box, rotate=0, **kw):
    d = {"from": a, "to": b, "box": {"left": 0, "top": 0, "width": 1, "height": 1}, "rotate": rotate, **kw}
    d["auto"] = box["auto"]
    return d


# 29.10.2026 (вечер), раскладка «окна рядом с говорящей»: вертикальные ролики парой и результат на весь экран ≤ 5 с, остальное окнами.
inserts = [
    # «0 ₽»: сырой исходник Кореи → наш монтаж в этом стиле (проба 80)
    ins(5.3, 10.2, "pair", v(B + "r-korea-raw.mp4", 5.3), v(B + "r-p80.mp4", 5.4, sfx=SN + "shutter.mp3"),
        labels=["исходник", "монтаж за 0 ₽"]),
    # результат «на автомате» (черновик партии №1)
    ins(25.0, 30.0, "single", v(B + "r-b1.mp4", 25.0)),
    # оригинал / повтор: Ната, Курчанов
    ins(42.05, 46.2, "pair", v(B + "r-nata-orig.mp4", 42.05), v(B + "r-nata-ours.mp4", 42.6, sfx=SN + "shutter.mp3"),
        labels=["оригинал", "повтор"]),
    ins(50.5, 55.3, "pair", v(B + "r-kurch-orig.mp4", 50.5), v(B + "r-kurch-ours.mp4", 51.2, sfx=SN + "shutter.mp3"),
        labels=["оригинал", "повтор"]),
    # анимация
    ins(59.2, 64.0, "single", v(B + "r-mult.mp4", 59.2, sfx=SB + "boing.mp3")),
    # «вы скидываете любой ролик и исходники»: чат с исходниками (библиотека, 059), не сток (слоумо запрещён)
    ins(67.9, 72.7, "single", v("assets/library/экран-чаты-соцсети/059-телеграм-исходники-чат.mp4", 67.9, sfx=SB + "sent.mp3")),
]

windows = [
    # хук: лицо + результат (ролик монтажёров из «февраля») в плашке телефона + заголовок
    {"from": 0.11, "to": 4.9, "box": {"left": 160, "top": 1118, "width": 320, "height": 570}, "rotate": -2, "src": B + "r-feb.mp4", "phone": True, "sfx": SN + "cash.mp3"},
    {"from": 0.11, "to": 4.9, "box": {"left": 600, "top": 1118, "width": 320, "height": 570}, "rotate": 2, "src": B + "r-vlad.mp4", "phone": True},
    # настоящая папка «ЛУЧШИЙ МОНТАЖ»
    win(14.0, 18.0, AUTO, -2, src="shots/best.mp4", sfx=SB + "click.mp3"),
    # навыки и анализ
    win(18.1, 22.1, AUTO, 2, ui={"kind": "terminal", "title": "claude code", "lines": ["> подключи навыки", "✓ remotion-best-practices", "✓ remotion-captions", "✓ remotion-create",
                                                                                      "> проанализируй весь этот объём", "✓ 10 роликов, 3 типа монтажа"], "times": [0, 0.6, 1.0, 1.4, 2.1, 3.4]},
        sfx=SB + "typing.mp3"),
    # итерации: настоящая папка «ЧЕРНОВИКИ»
    win(22.2, 25.0, AUTO, -2, src="shots/drafts.mp4", sfx=SB + "click.mp3"),
    win(30.6, 36.0, AUTO, 3, src=B + "m-thisisfine.mp4", loopFrames=81),
    # «вечный сотрудник 24/7»
    win(36.4, 40.6, AUTO, 2, ui={"kind": "terminal", "title": "claude code", "lines": ["> claude --status", "✓ работает 24/7", "✓ выходных: 0", "✓ сорванных дедлайнов: 0"], "times": [0, 0.8, 1.6, 2.4]},
        sfx=SB + "typing.mp3"),
]

punches = [
]

sfx = [
    {"at": 6.75, "src": SB + "boing.mp3", "volume": 0.25},  # «0 ₽»
    {"at": 28.99, "src": SN + "womp.mp3"},  # монтажёры
]

TITLE = {"text": "Ролик за 700–1000 ₽ теперь 0 ₽", "from": 0.11, "to": 3.11}

plan = {"video": "b2/b2-final.mp4", "faces": "public/b2/b2-faces.json", "end": 82.0,
        "phrases": phrases, "inserts": inserts, "windows": windows, "punches": punches, "sfx": sfx, "title": TITLE, "noSettle": True}
split_plates(plan, "public/b2/b2-cut-words.json")
f, total = remap(json.loads(Path("public/b2/b2-tight.json").read_text()))
plan = remap_plan(plan, f)
END_FINAL = 73.2  # конец речи = конец файла, хвоста нет
plan["end"] = END_FINAL
plan["phrases"][-1]["to"] = END_FINAL
for w in plan["windows"]:  # клип не застывает
    if w.get("src") and not w.get("loopFrames"):
        w["to"] = round(min(w["to"], w["from"] + duration(w["src"]) - 0.02), 3)
write(plan, "src/nata/b2-plan.json")
