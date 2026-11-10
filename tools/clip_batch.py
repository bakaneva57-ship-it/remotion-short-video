#!/usr/bin/env python3
"""Партия нарезок по плану knowledge/clips/batch-<источник>.json: [{n, t_from, t_to, music: "<тег>/<трек>"}] → montage.json (микс планов, подписи по центру, музыка) и сборка etot_build по очереди.
Использование: python3 tools/clip_batch.py <источник> [--skip 3,5] [--only 1,2]"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
src = sys.argv[1]
arg = lambda k: {int(x) for x in sys.argv[sys.argv.index(k) + 1].split(",")} if k in sys.argv else set()
skip, only = arg("--skip"), arg("--only")
for b in json.loads((HOME / f"knowledge/clips/batch-{src}.json").read_text(encoding="utf-8")):
    n = b["n"]
    if n in skip or (only and n not in only):
        continue
    d = HOME / "projects/dadaria-reels/media/clip-inserts" / src / f"{n:02d}"
    d.mkdir(parents=True, exist_ok=True)
    tag, track = b["music"].split("/")
    dst = HOME / "engine/remotion/public/assets/music" / f"{track}.mp3"
    if not dst.is_file():
        shutil.copy(HOME / "library/music" / tag / f"{track}.mp3", dst)
    tf = HOME / f"knowledge/clips/thesis-{src}.json"  # заголовок = первый из трёх вариантов (правило 30), конец «полное интервью» (правило 28)
    ti = (json.loads(tf.read_text(encoding="utf-8")).get(str(n), {}).get("titles") or [None])[0] if tf.is_file() else None
    (d / "montage.json").write_text(json.dumps({"layout": "mix", "capY": 0.50, "cap_back": "blur", "title": ti, "outro": "Полное интервью уже на канале", "music": {"src": f"assets/music/{track}.mp3", "volume": 0.03}}, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, str(HOME / "tools/etot_build.py"), src, str(n), str(b["t_from"]), str(b["t_to"])], capture_output=True, text=True)
    print(f"№{n}: {'готово' if r.returncode == 0 else 'ОШИБКА ' + r.stderr[-200:]}", flush=True)
