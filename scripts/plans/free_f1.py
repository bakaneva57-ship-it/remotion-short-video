"""Эксперимент 1 «смешно» (IMG_9324): монтаж на полной свободе, мемы, звуки, хаос. Запуск: .venv/bin/python -I scripts/plans/free_f1.py"""
import sys
sys.path.insert(0, "scripts/plans")
from free_lib import M, SF, lines, save  # noqa: E402

END = 46.85
FIX = [(r"клодкот", "Claude Code"), (r"ккладкодом", "Claude Code"), (r"клоду", "Claude"), (r"\bИ- посмотрим", "И посмотрим"), (r"\bИи-и\b", "И"), (r"классный релз", "классный рилс"),
       (r"спра,", "справа,"), (r"людям похуй,е", "людям пох*й,"), (r"ятут", "я тут")]
caps = lines("f1", FIX, group=3, maxchars=22)


def box(l, t, w, h):
    return {"left": l, "top": t, "width": w, "height": h}


def vid(src, a, b, bx, rot=0, **kw):
    return {"from": a, "to": b, "kind": "video", "src": src, "box": bx, "rotate": rot, "loopFrames": kw.pop("loop", 45), "border": "8px solid #fff", **kw}


def txt(text, a, b, bx, color="#ffe14d", size=100, rot=-3, **kw):
    return {"from": a, "to": b, "kind": "text", "text": text, "box": bx, "color": color, "size": size, "rotate": rot, "enter": kw.pop("enter", "pop"), "wobble": kw.pop("wobble", 3), **kw}


items = [
    txt("ЭКСПЕРИМЕНТ:\nСМЕШНО?", 0.2, 3.0, box(40, 250, 1000, 300), enter="drop"),
    vid(M + "cryinglaugh.mp4", 3.2, 6.0, box(560, 330, 460, 460), 4, wobble=2),
    txt("СУПЕР-\nФАНОВО!!!", 6.0, 8.0, box(40, 280, 1000, 460), "#7cf4ff", 120, -4, wobble=5),
    vid("memes/03_monkey.mp4", 8.0, 9.4, box(40, 330, 480, 480), -3),
    vid("memes/05_math.mp4", 9.5, 11.0, box(520, 330, 500, 500), 4),
    txt("📹 ➜ 🤖 ➜ 🎬", 11.0, 13.4, box(40, 330, 1000, 260), "#fff", 130, 0, wobble=4),
    vid(M + "rake.mp4", 13.4, 17.3, box(40, 330, 560, 420), -3, loop=100),
    vid("memes/11_stonks.mp4", 17.3, 21.0, box(520, 330, 500, 500), 4, loop=80),
    txt("ЗАБУДЬ\nВСЁ!!!", 21.1, 23.5, box(40, 300, 1000, 460), "#ff3b30", 130, -5, wobble=6),
    vid("memes/15_travolta.mp4", 23.5, 27.0, box(40, 330, 520, 420), 3, loop=90),
    vid("memes/01_cringe.mp4", 27.1, 28.3, box(500, 300, 520, 520), 5),
    vid("memes/27_whyalive.mp4", 28.3, 29.5, box(40, 520, 540, 540), -6),
    vid(M + "facepalm.mp4", 29.5, 30.7, box(380, 300, 640, 460), 3),
    vid(M + "chicken.mp4", 30.7, 31.7, box(40, 400, 520, 520), -4),
    vid(M + "dancecats.mp4", 31.7, 32.6, box(500, 420, 500, 490), 6),
    vid("memes/18_think.mp4", 32.6, 33.6, box(60, 330, 520, 420), -2),
    vid(M + "laughstreet.mp4", 33.6, 36.8, box(40, 260, 440, 530), -3, loop=190),
    txt("ХА-ХА-\nХА-ХА!!!", 33.8, 36.8, box(440, 300, 620, 400), "#ffe14d", 100, 5, wobble=6),
    txt("⬇ В ПРОФИЛЕ ⬇\nСЛЕДУЮЩИЕ\nЭКСПЕРИМЕНТЫ", 36.8, 41.6, box(40, 280, 1000, 520), "#fff", 82, -2, wobble=3),
    vid("memes/14_nope.mp4", 41.6, 43.6, box(500, 330, 520, 520), 3),
    vid("memes/12_pedro.mp4", 43.6, 45.2, box(40, 330, 520, 520), -3),
    vid("memes/16_wonder.mp4", 45.2, END, box(300, 300, 520, 520), 2),
]
sfx = [
    {"at": 0.3, "src": SF + "ding.mp3", "volume": 0.4}, {"at": 3.3, "src": SF + "laugh.mp3", "volume": 0.5}, {"at": 6.0, "src": SF + "airhorn.mp3", "volume": 0.35},
    {"at": 8.1, "src": SF + "bruh.mp3", "volume": 0.5}, {"at": 9.55, "src": SF + "scratch.mp3", "volume": 0.45}, {"at": 11.1, "src": SF + "boing.mp3", "volume": 0.5},
    {"at": 16.3, "src": SF + "slip.mp3", "volume": 0.5}, {"at": 17.4, "src": SF + "ding.mp3", "volume": 0.4}, {"at": 21.1, "src": SF + "scratch.mp3", "volume": 0.5},
    {"at": 21.2, "src": SF + "boom.mp3", "volume": 0.5}, {"at": 24.0, "src": SF + "wow.mp3", "volume": 0.45}, {"at": 27.1, "src": SF + "boom.mp3", "volume": 0.5},
    {"at": 29.5, "src": SF + "bruh.mp3", "volume": 0.5}, {"at": 30.7, "src": SF + "boing.mp3", "volume": 0.5}, {"at": 31.9, "src": SF + "rimshot.mp3", "volume": 0.5},
    {"at": 33.7, "src": SF + "laugh.mp3", "volume": 0.55}, {"at": 37.0, "src": SF + "ding.mp3", "volume": 0.4}, {"at": 41.7, "src": SF + "trombone.mp3", "volume": 0.45},
    {"at": 45.3, "src": SF + "applause.mp3", "volume": 0.5},
]
camera = []
for i, c in enumerate(caps):  # на каждую строку лёгкий наезд, чередуем сторону
    camera.append({"from": c["from"], "to": c["to"], "s0": 1.0, "s1": 1.10, "x": 0.35 if i % 2 else 0.65, "y": 0.4})
camera += [{"from": 21.1, "to": 23.5, "s0": 1.0, "s1": 1.3, "shake": 10, "x": 0.5, "y": 0.35}, {"from": 27.1, "to": 32.6, "s0": 1.05, "s1": 1.2, "shake": 16, "x": 0.5, "y": 0.4}]
camera.sort(key=lambda c: c["from"])
# перекрытия камеры: оставляем более поздний ключ (find берёт первый), убираем накладки
clean, last = [], 0
for c in camera:
    if c["from"] >= last - 1e-6:
        clean.append(c)
        last = c["to"]
plan = {"video": "v4/f1-final.mp4", "end": END, "captions": {"style": "pop", "lines": caps, "bottom": 340, "colors": ["#ffffff", "#ffe14d", "#7cf4ff", "#ff7ad9"]},
        "grade": [{"from": 0, "to": 21.1, "filter": "saturate(1.25) contrast(1.08)"}, {"from": 21.1, "to": 23.5, "filter": "grayscale(1) contrast(1.4)"},
                  {"from": 23.5, "to": 27.1, "filter": "saturate(1.8) hue-rotate(35deg)"}, {"from": 27.1, "to": 32.6, "filter": "saturate(2) contrast(1.2) hue-rotate(-30deg)"},
                  {"from": 32.6, "to": END, "filter": "saturate(1.3) contrast(1.1)"}],
        "camera": clean, "flashes": [{"at": 6.0, "color": "#ffe14d"}, {"at": 21.1, "color": "#fff"}, {"at": 27.1, "color": "#ff3b30"}, {"at": 29.5, "color": "#7cf4ff"}, {"at": 31.7, "color": "#ff7ad9"}, {"at": 33.6, "color": "#ffe14d"}],
        "items": items, "sfx": sfx, "music": {"src": "free/music-funny.mp3", "volume": 0.10}}
save(plan, "src/free/f1-plan.json")
