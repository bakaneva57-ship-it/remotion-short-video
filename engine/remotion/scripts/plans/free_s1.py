"""Эксперимент 2 «грустно» (IMG_9325): холодный цвет, виньетка, кино-полосы, дождь, грустная музыка. Запуск: .venv/bin/python -I scripts/plans/free_s1.py"""
import sys
sys.path.insert(0, "scripts/plans")
from free_lib import M, SF, lines, save  # noqa: E402

END = 63.2
FIX = [(r"клодкот", "Claude Code"), (r"Waycloud", "Claude"), (r"Remoad-Control", "Remote Control"), (r"\bК нахуй\b", "Что вы нах*й"), (r"э-э-э\.\.", "э-э…"), (r"\bСкоко\?", "Сколько?"), (r"выы", "вы")]
caps = lines("s1", FIX, group=4, maxchars=30)
SAD = "sepia(0.25) hue-rotate(175deg) saturate(0.45) brightness(0.8) contrast(1.1)"


def box(l, t, w, h):
    return {"left": l, "top": t, "width": w, "height": h}


def stock(src, a, b, op=0.38, **kw):
    return {"from": a, "to": b, "kind": "video", "src": src, "box": box(0, 0, 1080, 1920), "enter": "fade", "opacity": op, "shadow": False, "loopFrames": kw.pop("loop", 300), "filter": "grayscale(0.6) brightness(0.85)", **kw}


def meme(src, a, b, bx, op=0.92, **kw):
    return {"from": a, "to": b, "kind": "video", "src": src, "box": bx, "enter": "fade", "opacity": op, "loopFrames": kw.pop("loop", 60), "filter": "grayscale(0.85) brightness(0.85)", "border": "4px solid rgba(255,255,255,0.35)", **kw}


items = [
    stock("v4/st-sa1.mp4", 0.0, 42.3, 0.2, loop=1400),  # дождь поверх всего грустного куска
    meme("free/m/pablo.mp4", 3.0, 6.4, box(190, 520, 700, 700), loop=100),
    meme("memes/07_cry_cat.mp4", 6.8, 10.2, box(240, 560, 600, 600), loop=90),
    stock("v4/st-sa3.mp4", 10.8, 16.6, 0.4),
    stock("v4/st-sa2.mp4", 16.8, 23.6, 0.4),
    stock("v4/st-sa4.mp4", 23.8, 29.4, 0.4),
    meme("memes/08_oldbook.mp4", 29.6, 33.4, box(240, 540, 600, 600)),
    stock("v4/st-sa6.mp4", 33.5, 39.6, 0.4),
    {"from": 35.0, "to": 39.5, "kind": "text", "text": "…в другой стране", "box": box(60, 420, 960, 200), "color": "#dfe6f5", "size": 70, "enter": "fade", "wobble": 0, "rotate": 0},
    stock("v4/st-sa7.mp4", 39.9, 45.7, 0.4),
    meme("memes/32_pain.mp4", 42.4, 45.7, box(250, 520, 580, 580)),
    meme("free/m/why.mp4", 45.8, 48.6, box(240, 540, 600, 600), loop=42),
    {"from": 48.7, "to": 53.2, "kind": "text", "text": "(мне грустно)", "box": box(60, 520, 960, 200), "color": "#dfe6f5", "size": 64, "enter": "fade", "wobble": 0, "rotate": 0},
    stock("v4/st-sa5.mp4", 53.4, 56.7, 0.4),
    {"from": 59.0, "to": 62.9, "kind": "text", "text": "популярный\nблогер…", "box": box(60, 460, 960, 380), "color": "#dfe6f5", "size": 84, "enter": "fade", "wobble": 0, "rotate": 0},
]
sfx = [{"at": 3.2, "src": "nata/sfx/sadviolin.mp3", "volume": 0.4}, {"at": 42.4, "src": "nata/sfx/sadviolin.mp3", "volume": 0.5}, {"at": 48.7, "src": SF + "scratch.mp3", "volume": 0.4},
       {"at": 48.9, "src": SF + "violin.mp3", "volume": 0.5}, {"at": 59.1, "src": "nata/sfx/sadviolin.mp3", "volume": 0.55}]
camera = [{"from": 0, "to": 12, "s0": 1.0, "s1": 1.12, "x": 0.5, "y": 0.4}, {"from": 12, "to": 24, "s0": 1.12, "s1": 1.0, "x": 0.5, "y": 0.4},
          {"from": 24, "to": 42.3, "s0": 1.0, "s1": 1.22, "x": 0.5, "y": 0.38}, {"from": 42.3, "to": 48.6, "s0": 1.22, "s1": 1.45, "x": 0.5, "y": 0.33},
          {"from": 48.6, "to": 53.3, "s0": 1.0, "s1": 1.0}, {"from": 53.3, "to": 63.2, "s0": 1.0, "s1": 1.3, "x": 0.5, "y": 0.36}]
plan = {"video": "v4/s1-final.mp4", "end": END, "captions": {"style": "sad", "lines": caps, "bottom": 300},
        "grade": [{"from": 0, "to": 59.0, "filter": SAD}, {"from": 59.0, "to": END, "filter": "grayscale(1) brightness(0.75) contrast(1.15)"}],
        "camera": camera, "vignette": [{"from": 0, "to": END, "strength": 0.75}], "letterbox": [{"from": 0, "to": END}],
        "items": items, "sfx": sfx, "music": {"src": "free/music-sad.mp3", "volume": 0.2}}
save(plan, "src/free/s1-plan.json")
