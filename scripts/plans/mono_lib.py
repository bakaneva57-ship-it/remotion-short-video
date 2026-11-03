"""Сборка плана монолога «как Ната» из слов итогового клипа и списка окон (30.10.2026, папка «Вторая»).

build(clip, out, title, fixes, windows, hook, end): фразы из слов public/v2/<clip>-words.json (ошибки расшифровки правит fixes),
окна windows = [(от, до, ключ_стока, поворот)] кладутся в свободное место (auto_layout), хук = заголовок 3 с + один мем.
Голубая тема под небо. Запуск через планы v3.py, v4.py, v5.py.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
from plan_tools import duration, split_plates, write  # noqa: E402

Y = "v2/"
SN = "nata/sfx/"
SB = "b1/sfx/"
BLUE = "#5C9EE6"


def build(clip: str, out: str, title: str, fixes: list, windows: list, hook: tuple, final_end: float | None = None, d: str = "v2", maxw: int = 14, min_insert: float | None = None, center: bool = False) -> None:
    Y = f"{d}/"  # папка проекта: v2 («Вторая»), v3 («Третья»)
    words = json.loads(Path(f"public/{d}/{clip}-words.json").read_text())
    end = final_end or round(duration(f"{d}/{clip}-final.mp4") - 0.02, 2)
    phrases, cur, st = [], [], None
    for w in words:
        t = re.sub(r"(?i)(п)и(зд)", r"\1*\2", w["text"].strip())  # мат со звёздочкой (subtitle-rules)
        t = re.sub(r"(?i)(х)у(й|е)", r"\1*\2", t)
        t = re.sub(r"(?i)(еб)а(т|л|н)", r"\1*\2", t)
        st = w["startMs"] / 1000 if st is None else st
        cur.append(t)
        if t.endswith((".", "?", "!")) or len(cur) >= maxw:
            text = " ".join(cur)
            for a, b in fixes:
                text = re.sub(a, b, text)
            if text.strip(" .…"):
                phrases.append({"from": round(st, 3), "to": round(w["endMs"] / 1000 + 0.05, 3), "place": "body", "plates": [{"text": text, "at": round(st, 3)}]})
            cur, st = [], None
    if cur:
        phrases.append({"from": round(st, 3), "to": end, "place": "body", "plates": [{"text": " ".join(cur), "at": round(st, 3)}]})
    for a, b in zip(phrases, phrases[1:]):
        a["to"] = min(a["to"], round(b["from"] - 0.02, 3))
    phrases[-1]["to"] = end
    wins = []
    # хук: один цепляющий мем из интернета рядом с говорящей
    hsrc, hsize = hook
    from plan_tools import _face_span  # хук-мем под лицом по лицам этого клипа (а не по фиксированной высоте)
    span = _face_span({"faces": f"public/{d}/{clip}-faces.json", "punches": []}, 0.1, 5.0)
    htop = int(span[3] + 12) if span else 1040
    hsize = min(hsize, 1560 - htop)
    if hsize >= 260:
        wins.append({"from": 0.1, "to": 5.0, "hook": True, "box": {"left": (1080 - hsize) // 2, "top": htop, "width": hsize, "height": hsize}, "rotate": 2,
                     "src": Y + hsrc, "loopFrames": 40, "text": "paper", "sfx": SN + "shutter.mp3"})
    else:  # под лицом места нет (она низко в кадре): над головой или сбоку, по свободному месту
        wins.append({"from": 0.1, "to": 5.0, "hook": True, "box": {"left": 0, "top": 0, "width": 1, "height": 1}, "rotate": 2, "auto": {"ar": 1.0, "min_w": 260, "max_w": 400, "max_h": 400},
                     "src": Y + hsrc, "loopFrames": 40, "sfx": SN + "shutter.mp3"})
    inserts = []
    for spec in windows:
        # виды вставок чередуются (30.10.2026): "w" окно со стоком на исходнике, "m" мем-окно (файл v2/mm-<ключ>.mp4 по кругу),
        # "p" вставка на весь экран на фоне-сетке (сток v2/st-<ключ>.mp4)
        kind, a, b, key, rot = spec if len(spec) == 5 else ("w", *spec)
        if kind == "p":
            inserts.append({"from": a, "to": b, "layout": "single", "bg": "grid", "items": [{"src": f"{Y}st-{key}.mp4", "video": True, "at": a, "wide": True}]})
        elif kind == "m":
            wins.append({"from": a, "to": b, "box": {"left": 0, "top": 0, "width": 1, "height": 1}, "rotate": rot, "auto": ({"center": True, "cw": 560} if center else {"min_w": 360, "max_w": 560}),
                         "src": f"{Y}mm-{key}.mp4", "loopFrames": 60})
        else:
            wins.append({"from": a, "to": b, "box": {"left": 0, "top": 0, "width": 1, "height": 1}, "rotate": rot, "auto": ({"center": True} if center else {}), "src": f"{Y}st-{key}.mp4"})
    plan = {"video": f"{d}/{clip}-final.mp4", "faces": f"public/{d}/{clip}-faces.json", "end": end, "phrases": phrases, "inserts": inserts, "windows": wins,
            "punches": [], "sfx": [], "title": {"text": title, "from": 0.1, "to": 3.1, "fun": True}, "noSettle": True, "theme": {"main": BLUE}, "maxGap": 6.5}
    if min_insert:
        plan["minInsert"] = min_insert
    split_plates(plan, f"public/{d}/{clip}-words.json")
    # хук: первая фраза под заголовком не больше 2 строк (иначе подпись упирается в лицо)
    first = plan["phrases"][0]
    if len(first["plates"]) > 2 and first["from"] < 3.2:
        extra = first["plates"][2:]
        first["plates"] = first["plates"][:2]
        nxt = {"from": extra[0]["at"], "to": first["to"], "place": "body", "plates": extra}
        first["to"] = round(extra[0]["at"] - 0.02, 3)
        plan["phrases"].insert(1, nxt)
    write(plan, out)
