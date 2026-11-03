"""Эксперимент 4 «для ребёнка 5–10 лет» (IMG_9328): смена картинки каждые 1,3–2 с, мультики, яркие цвета, звуки. Запуск: .venv/bin/python -I scripts/plans/free_k1.py"""
import sys
sys.path.insert(0, "scripts/plans")
from free_lib import M, SF, lines, save  # noqa: E402

END = 54.5
FIX = [(r"откот", "Claude Code"), (r"\.\.\.кие", "яркие"), (r"и интернете", "интернете"), (r"дВГ-шная", "СДВГ-шная"), (r"\bИм и дальше и\b", "и дальше и"), (r"возьми\b", "возьми")]
caps = lines("k1", FIX, group=3, maxchars=20)
K = M + "k-"


def box(l, t, w, h):
    return {"left": l, "top": t, "width": w, "height": h}


# (от, до, файл, размер(ширина), позиция x, y, поворот, подпись-стикер)
SPEC = [
    (0.2, 2.3, K + "robot.mp4", 560, 40, 300, -4, "🤖"), (2.3, 3.7, K + "baby.mp4", 600, 440, 320, 5, "👶"), (3.7, 5.8, K + "kid.mp4", 620, 40, 300, -4, "5 ЛЕТ!"),
    (5.8, 7.3, K + "notes.mp4", 520, 500, 330, 6, "🔊"), (7.3, 8.7, K + "star.mp4", 520, 60, 330, -5, "⭐"), (8.7, 10.1, K + "thumbs.mp4", 640, 380, 320, 4, "👍"),
    (10.1, 12.4, K + "teacher.mp4", 560, 40, 300, -3, "📚"), (12.4, 15.1, K + "lego.mp4", 580, 460, 320, 4, "➕"), (15.1, 18.0, K + "tv.mp4", 700, 190, 320, -3, "📺"),
    (18.0, 19.6, K + "bear.mp4", 560, 40, 320, -5, "🌈"), (19.6, 21.2, "free/m/balloons.mp4", 360, 600, 300, 5, "🎈"), (21.2, 22.9, K + "dance.mp4", 640, 80, 310, -3, "🎉"),
    (22.9, 24.7, K + "mickey.mp4", 420, 560, 300, 5, "✨"), (24.7, 26.2, "free/m/corgi.mp4", 600, 60, 330, -4, "🐶"), (26.2, 27.5, "free/m/bubbles.mp4", 520, 500, 330, 6, "🫧"),
    (27.5, 29.6, K + "brain.mp4", 600, 220, 320, -2, "🧠"), (29.6, 31.7, "free/m/magnifier.mp4", 560, 440, 320, 4, "🔍"), (31.7, 33.6, "free/m/sponge.mp4", 620, 60, 320, -4, "📺"),
    (33.6, 35.6, K + "party.mp4", 560, 460, 320, 4, "🎈"), (35.6, 37.4, K + "swipe.mp4", 560, 60, 320, -4, "НЕ СВАЙПАЙ!"), (37.4, 39.4, "free/m/squirrel.mp4", 640, 380, 320, 3, "🐿️ О!"),
    (39.4, 41.2, K + "fireworks.mp4", 460, 80, 300, -3, "🎆"), (41.2, 43.6, K + "kid.mp4", 580, 460, 320, 4, "10 ЛЕТ!"), (43.6, 45.2, K + "luck.mp4", 700, 190, 320, -3, "🍀"),
    (45.2, 48.1, "free/m/confetti.mp4", 700, 190, 320, 3, "🎊"), (48.1, 50.4, K + "bird.mp4", 560, 60, 320, -4, "🕊️"), (50.4, 52.0, K + "chained.mp4", 560, 460, 320, 4, "⛓️"),
    (52.0, END, "free/m/monkeydab.mp4", 520, 280, 330, -3, "0 ₽"),
]
COL = ["#ffe14d", "#7cf4ff", "#ff7ad9", "#9dff6b", "#ffa94d"]
items, sfx, flashes = [], [], []
sfxs = [SF + "boing.mp3", SF + "ding.mp3", SF + "wow.mp3", SF + "sparkle.mp3", SF + "slip.mp3"]
for i, (a, b, src, w, x, y, rot, label) in enumerate(SPEC):
    h = w  # квадратные окна: мультики разных пропорций обрезаются по центру
    items.append({"from": a, "to": b, "kind": "video", "src": src, "box": box(x, y, w, h), "rotate": rot, "loopFrames": 45, "border": f"10px solid {COL[i % 5]}", "wobble": 3, "enter": "pop"})
    big = len(label) > 4
    items.append({"from": a + 0.05, "to": b, "kind": "text", "text": label, "box": box(60 if x > 300 else 480, y + h - 90, 540, 220) if big else box(x + (w - 220) // 2 if i % 2 else x - 20, 190, 260, 200),
                  "color": COL[(i + 2) % 5], "size": 70 if big else 150, "rotate": -rot, "enter": "drop", "wobble": 6})
    sfx.append({"at": a, "src": sfxs[i % 5], "volume": 0.4})
    flashes.append({"at": a, "color": COL[i % 5], "dur": 0.12})
sfx += [{"at": 45.2, "src": SF + "applause.mp3", "volume": 0.5}, {"at": 52.0, "src": SF + "trombone.mp3", "volume": 0.45}]
camera = []
t = 0.0
k = 0
while t < END - 1:
    camera.append({"from": round(t, 2), "to": round(min(t + 1.4, END), 2), "s0": 1.0, "s1": 1.1, "x": 0.35 if k % 2 else 0.65, "y": 0.4})
    t += 1.4
    k += 1
plan = {"video": "v4/k1-final.mp4", "end": END, "captions": {"style": "kid", "lines": caps, "bottom": 330, "colors": ["#ffffff", "#ffe14d", "#7cf4ff", "#ff7ad9", "#9dff6b"]},
        "grade": [{"from": 0, "to": END, "filter": "saturate(1.6) brightness(1.08) contrast(1.05)"}], "camera": camera, "flashes": flashes,
        "items": items, "sfx": sfx, "music": {"src": "free/music-kid.mp3", "volume": 0.14}}
save(plan, "src/free/k1-plan.json")
