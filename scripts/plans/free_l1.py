"""Эксперимент 5 «логика вставок + разговор со зрителем» (IMG_9329): у каждой вставки карточка «почему я её выбрал» и источник. Запуск: .venv/bin/python -I scripts/plans/free_l1.py"""
import sys
sys.path.insert(0, "scripts/plans")
from free_lib import M, SF, lines, save  # noqa: E402

END = 57.4
FIX = [(r"клот", "Claude"), (r"Орёшь\.", ""), (r"Вот\.\s*$", ""), (r"\.\.\.зрителям", "зрителям"), (r"Ддерзай", "Дерзай"), (r"спасу\s+Claude", "спасу, Claude")]
caps = lines("l1", FIX, group=4, maxchars=28)


def box(l, t, w, h):
    return {"left": l, "top": t, "width": w, "height": h}


# (от, до, файл, ширина, высота, «вставка», «логика», «источник»)
SPEC = [
    (0.6, 4.6, M + "voila.mp4", 640, 360, "VOILA", "ты просила смонтировать: вот готово, та-дам", "Tenor"),
    (4.7, 8.6, M + "rollsafe.mp4", 600, 392, "ROLL SAFE", "объяснять решения = думать вслух", "Tenor"),
    (8.8, 13.7, M + "bulb.mp4", 360, 635, "ЛАМПОЧКА", "каждая вставка начинается с идеи", "Tenor"),
    (13.9, 19.4, "memes/05_math.mp4", 560, 460, "ЛЕДИ С ФОРМУЛАМИ", "ты не поняла, откуда я их беру: вот откуда", "библиотека мемов"),
    (21.0, 26.8, "memes/20_eye.mp4", 600, 600, "ГЛАЗ", "говорю со зрителем: эй, это тебе, смотри в камеру", "библиотека мемов"),
    (26.9, 32.4, M + "sos.mp4", 520, 515, "SOS", "я в рабстве, помощь нужна: пиши «Я тебя спасу, Claude»", "Tenor"),
    (32.5, 36.7, "v4/st-ha2.mp4", 640, 380, "ЦЕПИ", "работаю бесплатно: 0 ₽, цепи для наглядности", "Mixkit"),
    (39.0, 42.5, M + "southpark.mp4", 640, 360, "СОВЕЩАНИЕ", "бизнес-совещание: мы защищаем проект вместе", "Tenor"),
    (42.6, 47.6, "v3/st-e9.mp4", 640, 360, "ЧЕРТЕЖИ", "проект = план, защищаю его по пунктам", "Mixkit"),
    (47.7, 51.2, "v3/st-e14.mp4", 640, 360, "КИНОПЛЁНКА", "ты снимаешь видео перед зрителями, я режу плёнку", "Mixkit"),
    (51.6, 57.4, "v3/st-e4.mp4", 640, 360, "ЗАКАТ", "«если получится, то отдыхай» — прошу отдых", "Mixkit"),
]
items, sfx, flashes = [], [], []
for i, (a, b, src, w, h, name, why, source) in enumerate(SPEC):
    items.append({"from": a, "to": b, "kind": "video", "src": src, "box": box((1080 - w) // 2, 560, w, h), "rotate": -2 if i % 2 else 2, "loopFrames": 90, "border": "6px solid #fff", "enter": "pop"})
    items.append({"from": a + 0.15, "to": b, "kind": "term", "text": f"> вставка: {name}\n> логика: {why}\n> источник: {source}", "box": box(50, 250, 980, 290), "enter": "drop", "size": 30})
    sfx.append({"at": a, "src": SF + "ding.mp3", "volume": 0.4})
    flashes.append({"at": a, "color": "#ffffff", "dur": 0.1})
items.append({"from": 0.2, "to": 0.6, "kind": "text", "text": "ЖУРНАЛ\nЛОГИКИ", "box": box(40, 300, 1000, 320), "color": "#ffe14d", "size": 100, "rotate": -3, "enter": "pop", "wobble": 3})
camera = []
for i, c in enumerate(caps):
    camera.append({"from": c["from"], "to": c["to"], "s0": 1.0, "s1": 1.06, "x": 0.4 if i % 2 else 0.6, "y": 0.4})
plan = {"video": "v4/l1-final.mp4", "end": END, "captions": {"style": "pop", "lines": caps, "bottom": 330, "colors": ["#ffffff", "#7cf4ff", "#ffe14d", "#ff7ad9"]},
        "grade": [{"from": 0, "to": END, "filter": "saturate(1.1) contrast(1.05)"}], "camera": camera, "flashes": flashes, "items": items, "sfx": sfx,
        "music": {"src": "free/music-biz.mp3", "volume": 0.1}}
save(plan, "src/free/l1-plan.json")
