"""План ролика партии 28.10 №1: «навайбкодила мультик брату через Claude Code» (стиль «как Ната», автономно по чек-листу).

Время по ролику без пауз public/b1/b1-tight.mp4 (слова public/b1/b1-words.json), пересчёт не нужен.
Вставки: свой мультик «Макс» (public/b1/c-*.mp4), «Три кота» (референс пользователя), герои и фоны из Magnific (public/lyova),
интерфейсы кодом (папки, терминал Claude Code, чат, рендер, сообщение маме). Цифры в терминале из docs/projects/kids-max/three-cats-analysis.md.
Запуск: .venv/bin/python -I scripts/plans/b1.py
"""

import sys

sys.path.insert(0, "scripts")
import json  # noqa: E402
from pathlib import Path  # noqa: E402

from plan_tools import duration, write, remap, unmap, remap_plan  # noqa: E402

B = "b1/"
L = "lyova/"
SB = "b1/sfx/"
SN = "nata/sfx/"
WIN_WIDE = {"left": 440, "top": 770, "width": 600, "height": 338}  # ниже лица и наезда (лицо x≈0,4, y≈0,27), выше подписей
MEME_L = {"left": 50, "top": 150, "width": 290, "height": 514}  # лицо справа (x≈0,72)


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


def img(src, at, **kw):
    return {"src": src, "at": at, **kw}


def ui(kind, at, lines, times=None, title=None, image=None, sfx=None):
    u = {"kind": kind, "lines": lines}
    if times:
        u["times"] = times
    if title:
        u["title"] = title
    if image:
        u["image"] = image
    d = {"card": "ui", "at": at, "ui": u}
    if sfx:
        d["sfx"] = sfx
    return d


def ins(a, b, layout, *items):
    return {"from": a, "to": b, "layout": layout, "items": list(items)}


SPEECH_END = 82.38
END = round(SPEECH_END + 1.4, 2)

phrases = [
    ph(0.07, 3.22, [pl("у меня нет заказов на вайб-кодинг,", 0.07), pl("поэтому я взяла заказ от мамы", 1.59, True)]),
    ph(3.27, 6.05, [pl("и навайбкодила", 3.27)], ["мультик брату"], 4.23),
    ph(6.11, 10.42, [pl("для этого я создала папку «Три кота пример»,", 6.11), pl("куда загрузила серию «Трёх котов»,", 8.67, True)]),
    ph(10.47, 14.12, [pl("чтобы Claude Code проанализировал,", 10.47), pl("что это такое вообще", 11.99, True), pl("и какие приёмы они используют", 12.87)]),
    ph(14.19, 18.6, [pl("потом подключила к Claude Code", 14.19), pl("Magnific,", 15.59, True)], ["карточки персонажей"], 16.99),
    ph(18.67, 24.62, [pl("давайте посмотрим папки,", 18.67), pl("которые он создал", 20.01, True)]),
    ph(24.69, 29.02, [pl("фоны отдельно создал сам,", 24.69)], ["по моему голосовому", "описанию"], 27.13),
    ph(29.09, 35.55, [pl("затем я подключила Fish Audio по API", 29.09), pl("и сказала брать оттуда озвучки", 31.89, True), pl("для всех персонажей", 34.33)]),
    ph(35.61, 37.72, [pl("это Коржик, мама, кот, папа, кот", 35.61, True)]),
    ph(37.77, 41.9, [pl("и отдельно с ChatGPT", 37.77), pl("придумала сценарий", 39.13, True), pl("и закинула его в Claude Code", 40.51)]),
    ph(41.95, 48.2, [pl("и всё, что мне оставалось делать,", 41.95), pl("это согласовывать с Claude Code", 43.51, True), pl("первые минуты и версии видео", 45.51)]),
    ph(48.27, 53.1, [pl("в итоге я забила", 48.27), pl("и на ночь поставила рендериться", 49.99, True)], ["видос на 10 минут"], 51.91),
    ph(53.15, 55.2, [pl("он сделал его за ночь,", 53.15), pl("я скинула его маме", 54.23, True)]),
    ph(55.23, 57.2, [pl("и вот что я поняла", 55.23)], ["из этого эксперимента"], 56.11),
    ph(57.27, 61.7, [pl("во-первых, сейчас можно легко взять", 57.27), pl("механику любого мультика,", 58.99, True)], ["те же «Три кота»"], 60.65),
    ph(61.77, 67.5, [pl("настроить систему и делать", 61.77), pl("свою серию мультиков на YouTube", 63.33, True)], ["с помощью вайб-кодинга"], 65.77),
    ph(67.57, 70.82, [pl("затем вам больше не нужно хавать", 67.57)], ["непонятные смыслы", "для ваших детей"], 69.13),
    ph(70.89, 75.45, [pl("вы можете сами создавать их,", 70.89), pl("сами решать, что в этом мультике будет,", 72.49, True), pl("и отвечать за сценарий", 74.21)]),
    ph(75.53, 78.0, [pl("чтобы внести", 75.53)], ["умную мысль", "в голову ребёнка"], 76.09),
    ph(78.05, END, [pl("ну и, в-третьих, подписаться на этот канал", 78.05), pl("тут я рассказываю про ИИ-контент через нейронки", 79.79, True)]),
]

AUTO = {"auto": {"min_w": 270}}  # версия v4, одобрена 29.10
WB = {"left": 140, "top": 1010, "width": 800, "height": 450}  # широкое окно под лицом (лицо y≈0,41, низ лица ≈1000 px)
CARD_L = {"left": 90, "top": 1010, "width": 400, "height": 480}  # карточки героев парой
CARD_R = {"left": 530, "top": 1010, "width": 400, "height": 480}
PHONE = {"left": 150, "top": 1000, "width": 780, "height": 470}  # хук: результат в плашке телефона (альбомно)
PHONE_P = {"left": 330, "top": 1000, "width": 420, "height": 500}  # переписка в телефоне


def win(a, b, box, rotate=0, **kw):
    d = {"from": a, "to": b, "box": box, "rotate": rotate, **kw}
    if "auto" in box:
        d["auto"] = box["auto"]
        d["box"] = {"left": 0, "top": 0, "width": 1, "height": 1}
    return d


# 29.10.2026 (вечер), новая раскладка: говорящая в кадре всегда, вставки окнами под лицом, полноэкранно только концовка (5 с), музыки нет.
inserts = [
    # переписка с мамой на весь экран (лицо крупно, окну рядом негде), 4 с
    {"from": 53.15, "to": 57.3, "layout": "single", "items": [{"card": "ui", "at": 53.15, "sfx": SB + "sent.mp3",
                                                              "ui": {"kind": "message", "title": "Мама", "lines": ["мультик-лёва.mp4"], "image": B + "c-track.jpg"}}]},
]

windows = [
    # хук: лицо + результат (мультик) в плашке телефона + заголовок
    win(0.07, 6.05, {"auto": {"ar": 780 / 470, "max_h": 470}}, 0, src=B + "c-hook.mp4", phone=True, sfx=SB + "boing.mp3"),
    # настоящая папка «три кота пример» → серия «Трёх котов»
    win(6.11, 10.3, AUTO, -2, src="shots/tri.mp4", sfx=SB + "click.mp3"),
    win(10.3, 14.6, AUTO, 2, src=B + "cats-home4.mp4"),
        # карточки героев Magnific: два окна параллельно, картинки сменяются каждые 2 с
    win(14.19, 18.65, {"auto": {"ar": 0.85, "max_h": 470, "min_w": 230}}, -3, imgs=[L + "chars/max/happy.png", L + "chars/mama/happy.png", L + "chars/max/proud.png", L + "chars/gremlin/amazed.png"], contain=True, sfx=SN + "shutter.mp3"),
    # папки: мультик-сборка → герои-база → фоны, потом «Комната решений» из мультика
    win(18.67, 24.4, AUTO, 0, src="shots/sborka.mp4", sfx=SB + "click.mp3"),
    win(24.4, 29.1, AUTO, -2, src=B + "c-room.mp4"),
        # озвучка Fish: терминал; сценарий в ChatGPT: переписка в телефоне
    win(32.25, 37.72, AUTO, 0, ui={"kind": "terminal", "title": "claude code", "lines": ["> fish.audio: озвучь всех героев", "✓ голос: Коржик", "✓ голос: мама", "✓ голос: кот", "✓ голос: папа"],
                                 "times": [0, 3.36, 4.32, 4.64, 4.92]}, sfx=SB + "typing.mp3"),
    win(37.77, 42.0, {"auto": {"ar": 0.84, "max_h": 500}}, 2, phone=True, ui={"kind": "chat", "title": "ChatGPT", "lines": ["Придумай сценарий мультика про машинку Макса для мальчика 5 лет",
                                                                                              "Сцена 1. Гараж.", "Маленькая синяя машинка Макс строит трассу из игрушек…"]}),
    # версия «гаража» → ночной рендер → маме
    win(44.0, 48.2, AUTO, 2, src=B + "c-garage2.mp4"),
    win(48.27, 53.1, AUTO, -2, ui={"kind": "render", "title": "render: мультик 10:00", "lines": []}, sfx="assets/sfx/riser.mp3"),
    # механика любого мультика: «Три кота», дальше наша серия
    win(57.27, 61.8, AUTO, -2, src=B + "cats-sailor45.mp4"),
    win(61.8, 66.3, AUTO, 2, src=B + "c-race4.mp4"),
    win(67.57, 71.7, MEME_L, 3, src=B + "m-skibidi.mp4", sfx=SB + "skibidi.mp3"),
]

punches = [
    {"from": 66.35, "to": 67.55, "scale": 1.5, "x": 0.49, "y": 0.25},
]

sfx = [
    {"at": 76.09, "src": SB + "boing.mp3", "volume": 0.25},
]

TITLE = {"text": "Мультик брату за ночь", "from": 0.07, "to": 3.07}

plan = {"video": "b1/b1-final.mp4", "faces": "public/b1/b1-faces.json", "end": END,
        "phrases": phrases, "inserts": inserts, "windows": windows, "punches": punches, "sfx": sfx, "title": TITLE}
# время выше записано по первой дорезке (b1-tight-old.json); переводим в нарезку, потом в итоговый ролик
tight = json.loads(Path("public/b1/b1-tight.json").read_text())
plan = remap_plan(plan, unmap(json.loads(Path("public/b1/b1-tight-old.json").read_text())))
f, total = remap(tight)
plan = remap_plan(plan, f)
for w in plan["windows"]:  # клип не застывает: окно не длиннее клипа
    if w.get("src") and w["src"].startswith("b1/c-") or w.get("src", "").startswith("b1/cats"):
        w["to"] = round(min(w["to"], w["from"] + duration(w["src"]) - 0.02), 3)
# концовка (время итогового ролика): говорящая до конца речи, хвоста нет (кадр 1 с запрещён); последние 5 с аккаунт на весь экран
END_FINAL = 85.8
plan["end"] = END_FINAL
plan["phrases"][-1]["to"] = END_FINAL
plan["windows"].append(win(END_FINAL - 11.5, END_FINAL - 6.5, AUTO, 2, src=B + "c-moral4.mp4"))
plan["inserts"].append({"from": END_FINAL - 5.0, "to": END_FINAL, "layout": "single", "items": [{"card": "account", "at": END_FINAL - 5.0, "sfx": SN + "notify.mp3"}]})
write(plan, "src/nata/b1-plan.json")
