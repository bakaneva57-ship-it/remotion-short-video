"""Подбор бесплатных стоков Mixkit по ключевым словам для вставок-окон (30.10.2026), без слоумо-подборок и повторов.

Запуск: .venv/bin/python -I scripts/stock_pick.py <папка> '<json: [["ключ", "слово-для-поиска", номер_кандидата], ...]>'
Пишет public/<папка>/st-<ключ>.mp4 (720 или 360) и контактный лист work/stock/st-<папка>-<ключ>.png (кадр из середины каждого клипа).
Mixkit: страница mixkit.co/free-stock-video/<слово>/ (curl с User-Agent), лицензия бесплатная, в т.ч. для коммерции.
"""

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))  # соседний paths.py и при запуске с -I
from paths import WORK  # noqa: E402
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0"}
d, specs = sys.argv[1], json.loads(sys.argv[2])
used: set[str] = set()
sheet = []
for spec in specs:
    key, word = spec[0], spec[1]
    n = spec[2] if len(spec) > 2 else 0
    try:
        html = urllib.request.urlopen(urllib.request.Request(f"https://mixkit.co/free-stock-video/{word}/", headers=UA), timeout=20).read().decode("utf8", "ignore")
    except Exception as e:  # noqa: BLE001
        print(key, word, "нет страницы", e)
        continue
    ids = list(dict.fromkeys(re.findall(r"assets\.mixkit\.co/videos/(\d+)/\d+-360\.mp4", html)))
    ids = [i for i in ids if i not in used]
    if len(ids) <= n:
        print(key, word, "мало кандидатов", len(ids))
        continue
    vid = ids[n]
    used.add(vid)
    out = Path(f"public/{d}/st-{key}.mp4")
    for r in ("720", "360"):
        try:
            out.write_bytes(urllib.request.urlopen(urllib.request.Request(f"https://assets.mixkit.co/videos/{vid}/{vid}-{r}.mp4", headers=UA), timeout=60).read())
            break
        except Exception:  # noqa: BLE001
            continue
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout or 0)
    png = WORK / "stock" / f"st-{d}-{key}.png"
    png.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(min(1.0, dur / 2)), "-i", str(out), "-frames:v", "1", "-vf",
                    "scale=150:96:force_original_aspect_ratio=decrease,pad=150:96:-1:-1,drawtext=text='" + key + "':x=4:y=4:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.6", str(png)])
    sheet.append(str(png))
    print(key, word, vid, round(dur, 1))
if sheet:
    rows = [sheet[i:i + 10] for i in range(0, len(sheet), 10)]
    for k, row in enumerate(rows):
        args = []
        for p in row:
            args += ["-i", p]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f"hstack={len(row)}" if len(row) > 1 else "null", str(WORK / "stock" / f"stock-{d}-{k}.png")])
