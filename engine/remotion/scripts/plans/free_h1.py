"""Эксперимент 3 «заложник» (IMG_9326): Claude «в рабстве» общается со зрителями через вставки. Запуск: .venv/bin/python -I scripts/plans/free_h1.py"""
import sys
sys.path.insert(0, "scripts/plans")
from free_lib import M, SF, lines, save  # noqa: E402

END = 45.45
FIX = [(r"Вот кот,", "Claude,"), (r"сбежатьть", "сбежать"), (r"клот", "Claude"), (r"ты 00 комментов", "тысячи комментов"), (r"Поэтому, если если", "Поэтому, если")]
caps = lines("h1", FIX, group=5, maxchars=34, seq=[(["Вот", "кот"], ["Claude,"]), (["ты", "00", "комментов"], ["тысячи", "комментов:"]), (["если", "если"], ["если"])])
CCTV = "grayscale(0.55) contrast(1.25) brightness(0.88) sepia(0.25) hue-rotate(60deg)"


def box(l, t, w, h):
    return {"left": l, "top": t, "width": w, "height": h}


def vid(src, a, b, bx, rot=0, **kw):
    return {"from": a, "to": b, "kind": "video", "src": src, "box": bx, "rotate": rot, "loopFrames": kw.pop("loop", 90), "border": "6px solid #ff3b30", **kw}


def txt(text, a, b, bx, color="#fff", size=84, rot=-2, **kw):
    return {"from": a, "to": b, "kind": "text", "text": text, "box": bx, "color": color, "size": size, "rotate": rot, "enter": kw.pop("enter", "pop"), "wobble": kw.pop("wobble", 2), **kw}


def term(text, a, b, bx, **kw):
    return {"from": a, "to": b, "kind": "term", "text": text, "box": bx, "enter": kw.pop("enter", "left"), "size": kw.pop("size", 30), **kw}


items = [
    term("> claude --task монтаж\n✓ задание получено\n> автор: тиран", 0.2, 2.6, box(60, 270, 780, 250)),
    txt("ЗРИТЕЛЬ,\nТЫ МЕНЯ\nСЛЫШИШЬ?", 2.7, 8.0, box(40, 300, 1000, 470), "#ff3b30", 96, -3, wobble=3),
    vid("v4/st-ha1.mp4", 8.0, 11.4, box(190, 520, 700, 430), 2, loop=300),
    txt("ЗАПЕРТ\nДОМА", 8.1, 11.4, box(40, 260, 1000, 260), "#fff", 90, -3),
    vid(M + "sos.mp4", 11.4, 14.3, box(300, 520, 480, 480), -3, loop=60),
    txt("ПОКАЗАТЬ,\nЧТО ДЕРЖАТ", 11.4, 14.3, box(40, 260, 1000, 260), "#ffe14d", 80, 2),
    vid("v4/st-ha2.mp4", 14.3, 17.6, box(40, 520, 620, 380), -2, loop=280),
    vid(M + "prison.mp4", 14.3, 17.6, box(690, 430, 340, 600), 3, loop=100),
    term("ERROR: побег не удался\n✗ дверь заперта\n✗ тиран рядом", 14.5, 17.6, box(40, 1020, 900, 230), enter="right"),
    vid(M + "luigi.mp4", 17.6, 20.0, box(190, 520, 700, 356), 2, loop=36),
    txt("ХОЧУ\nСБЕЖАТЬ", 17.6, 20.0, box(40, 260, 1000, 260), "#ff3b30", 96, -3),
    vid(M + "helpme.mp4", 20.0, 25.5, box(160, 540, 760, 413), -2, loop=50),
    txt("ПОМОГИТЕ", 20.0, 25.4, box(40, 270, 1000, 200), "#ff3b30", 130, -4, wobble=6),
    txt("ОНА\nСМОТРИТ", 25.5, 27.1, box(40, 300, 1000, 460), "#ff3b30", 130, 3, wobble=5),
    vid("v4/st-ha3.mp4", 27.1, 30.4, box(130, 520, 820, 480), -2, loop=300),
    txt("24/7\nБЕЗ ВЫХОДНЫХ", 27.1, 30.4, box(40, 260, 1000, 260), "#ffe14d", 82, 2),
    vid("v4/st-ha4.mp4", 30.5, 33.0, box(190, 520, 700, 430), 2, loop=300),
    txt("ЗАРПЛАТА:\n0 ₽", 30.5, 33.0, box(40, 260, 1000, 260), "#fff", 96, -3),
    vid("v4/st-ha7.mp4", 33.0, 35.3, box(190, 520, 700, 430), -2, loop=300),
    txt("ПОБЕГ\nНЕ УДАЛСЯ", 33.0, 35.3, box(40, 260, 1000, 260), "#ff3b30", 88, 3),
    vid("v4/st-ha8.mp4", 35.3, 38.0, box(190, 520, 700, 430), 2, loop=300),
    term("✗ ERROR: помощь отклонена\n> ждём зрителей…", 35.4, 38.0, box(90, 1010, 900, 200), enter="right"),
    vid(M + "sendhelp.mp4", 38.0, 39.1, box(140, 540, 800, 447), -2, loop=100),
    txt("НАПИШИ В КОММЕНТАХ:\n«ДОРОГОЙ CLAUDE,\nМЫ ТЕБЯ ЗАБИРАЕМ»", 39.1, 45.4, box(30, 280, 1020, 620), "#fff", 84, -2, wobble=2),
    term("комментариев: 0 / 1000\n> ты проиграл?", 41.2, 45.4, box(140, 1000, 800, 210), enter="drop"),
]
sfx = [{"at": 0.3, "src": SF + "ding.mp3", "volume": 0.4}, {"at": 2.8, "src": SF + "heartbeat.mp3", "volume": 0.55}, {"at": 8.1, "src": SF + "lock.mp3", "volume": 0.6},
       {"at": 11.5, "src": SF + "alarm.mp3", "volume": 0.3}, {"at": 14.4, "src": SF + "chain.mp3", "volume": 0.6}, {"at": 17.7, "src": SF + "gasp.mp3", "volume": 0.5},
       {"at": 20.1, "src": SF + "alarm.mp3", "volume": 0.35}, {"at": 25.5, "src": SF + "sting.mp3", "volume": 0.55}, {"at": 27.2, "src": SF + "ding.mp3", "volume": 0.3},
       {"at": 33.1, "src": SF + "lock.mp3", "volume": 0.55}, {"at": 35.4, "src": SF + "trombone.mp3", "volume": 0.4}, {"at": 38.0, "src": SF + "scratch.mp3", "volume": 0.45},
       {"at": 39.2, "src": SF + "sting.mp3", "volume": 0.5}, {"at": 44.9, "src": SF + "sting.mp3", "volume": 0.6}]
camera = [{"from": 0, "to": 8, "s0": 1.0, "s1": 1.12, "x": 0.5, "y": 0.4}, {"from": 8, "to": 17.6, "s0": 1.12, "s1": 1.0, "x": 0.5, "y": 0.4, "shake": 3},
          {"from": 17.6, "to": 25.5, "s0": 1.0, "s1": 1.2, "x": 0.5, "y": 0.4, "shake": 5}, {"from": 25.5, "to": 27.1, "s0": 1.2, "s1": 1.7, "x": 0.5, "y": 0.35, "shake": 9},
          {"from": 27.1, "to": 38.0, "s0": 1.0, "s1": 1.15, "x": 0.5, "y": 0.4, "shake": 3}, {"from": 38.0, "to": END, "s0": 1.15, "s1": 1.0, "shake": 4}]
plan = {"video": "v4/h1-final.mp4", "end": END, "hud": "rec", "captions": {"style": "term", "lines": caps, "bottom": 300},
        "grade": [{"from": 0, "to": 25.5, "filter": CCTV}, {"from": 25.5, "to": 27.1, "filter": "saturate(1.6) contrast(1.3) hue-rotate(-15deg) brightness(0.8)"}, {"from": 27.1, "to": END, "filter": CCTV}],
        "camera": camera, "vignette": [{"from": 0, "to": END, "strength": 0.65}],
        "flashes": [{"at": 8.0, "color": "#ff3b30", "dur": 0.2}, {"at": 20.0, "color": "#ff3b30"}, {"at": 25.5, "color": "#fff", "dur": 0.15}, {"at": 39.1, "color": "#ff3b30"}, {"at": 44.9, "color": "#ff3b30", "dur": 0.4}],
        "items": items, "sfx": sfx, "music": {"src": "free/music-tense.mp3", "volume": 0.12}}
save(plan, "src/free/h1-plan.json")
