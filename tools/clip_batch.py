#!/usr/bin/env python3
"""Партия нарезок по плану knowledge/clips/batch-<источник>.json: [{n, t_from, t_to, music: "<тег>/<трек>"}] → montage.json (микс планов, подписи по центру, музыка) и сборка etot_build по очереди.
Использование: python3 tools/clip_batch.py <источник> [--skip 3,5] [--only 1,2] [--jobs 2] [--draft]
--jobs N: N рендеров сразу; --draft: чёрновое качество (540×960, быстро), потом пересборка без --draft; вставки из своей библиотеки: knowledge/clips/inserts-lib-<источник>.json"""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
src = sys.argv[1]
arg = lambda k: {int(x) for x in sys.argv[sys.argv.index(k) + 1].split(",")} if k in sys.argv else set()
skip, only = arg("--skip"), arg("--only")
lib = HOME / f"knowledge/clips/inserts-lib-{src}.json"
LIB = json.loads(lib.read_text(encoding="utf-8")).get("clips", {}) if lib.is_file() else {}
jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 1
env = {**os.environ, **({"ETOT_DRAFT": "1"} if "--draft" in sys.argv else {})}


COVERLESS = {4, 6, 11}  # её слова 10.11: у этих концовка «как есть» (блюр с текстом), обложка у остальных


def prepare(b: dict) -> None:
    n = b["n"]
    d = HOME / "projects/dadaria-reels/media/clip-inserts" / src / f"{n:02d}"
    d.mkdir(parents=True, exist_ok=True)
    tag, track = b["music"].split("/")
    dst = HOME / "engine/remotion/public/assets/music" / f"{track}.mp3"
    if not dst.is_file():
        shutil.copy(HOME / "library/music" / tag / f"{track}.mp3", dst)
    tf = HOME / f"knowledge/clips/thesis-{src}.json"  # заголовок = первый из трёх вариантов (правило 30), конец «полное интервью» (правило 28)
    ti = (json.loads(tf.read_text(encoding="utf-8")).get(str(n), {}).get("titles") or [None])[0] if tf.is_file() else None
    extra = []
    for e in LIB.get(str(n), []):
        f = HOME / "engine/remotion/public" / e["src"]
        if f.is_file():
            shutil.copy(f, d / f.name)
            extra.append({"file": f.name, "phrase": e["phrase"]})
    (d / "montage.json").write_text(json.dumps({"layout": "mix", "capY": 0.50, **b.get("montage", {}), "cap_back": "blur", "title": ti, "outro": "Полное интервью уже на канале", **({"outro_cover": f"etot/cover-{src.lower()}.png"} if (HOME / f"engine/remotion/public/etot/cover-{src.lower()}.png").is_file() and n not in COVERLESS else {}), "ins_extra": extra, "music": {"src": f"assets/music/{track}.mp3", "volume": 0.03}}, ensure_ascii=False), encoding="utf-8")


def build(b: dict) -> str:
    n = b["n"]
    prepare(b)
    r = subprocess.run([sys.executable, str(HOME / "tools/etot_build.py"), src, str(n), str(b["t_from"]), str(b["t_to"])], capture_output=True, text=True, env=env)
    msg = f"№{n}: {'готово' if r.returncode == 0 else 'ОШИБКА ' + r.stderr[-200:]}"
    print(msg, flush=True)
    return msg


todo = [b for b in json.loads((HOME / f"knowledge/clips/batch-{src}.json").read_text(encoding="utf-8")) if b["n"] not in skip and (not only or b["n"] in only)]
if "--order" in sys.argv:  # порядок задач: --order 4,6,9,…
    order = [int(x) for x in sys.argv[sys.argv.index("--order") + 1].split(",")]
    todo.sort(key=lambda b: order.index(b["n"]) if b["n"] in order else 99)
with ThreadPoolExecutor(max_workers=jobs) as ex:
    list(ex.map(build, todo))
