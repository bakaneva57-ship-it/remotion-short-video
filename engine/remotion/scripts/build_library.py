"""Раскладывает вставки по папкам public/assets/library/<категория>/ и пишет data/library.json.
Вход: work/library/lib.json (список файлов с путями) и scripts/library_seed.py (разметка). Запуск: .venv/bin/python scripts/build_library.py"""
from __future__ import annotations
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))  # соседний paths.py и при запуске с -I
from paths import WORK  # noqa: E402
import json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, "scripts")
from library_seed import C, S  # noqa: E402

root = Path("inbox/past")
out_root = Path("public/assets/library")
src = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else WORK / "library" / "lib.json").read_text(encoding="utf-8"))
items = []


def crop_for_bars(path: Path) -> str | None:
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-ss", "1", "-t", "3", "-i", str(path), "-vf", "cropdetect=24:2:0", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    found = re.findall(r"crop=(\d+:\d+:\d+:\d+)", r)
    return found[-1] if found else None


for v in src:
    i = v["id"]
    if i not in S:
        print("пропуск", i, v["path"])
        continue
    cat, slug, tags, when, flags = S[i]
    folder = out_root / C[cat]
    folder.mkdir(parents=True, exist_ok=True)
    dst = folder / f"{i:03d}-{slug}.mp4"
    flag_list = [f for f in flags.split(",") if f]
    if not dst.exists():
        vf = ["scale='min(1080,iw)':-2"]
        if "bars" in flag_list:
            crop = crop_for_bars(root / v["path"])
            if crop:
                vf.insert(0, f"crop={crop}")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(root / v["path"]), "-vf", ",".join(vf) + ",fps=30",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-g", "30", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(dst)],
            check=True,
        )
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                        "-of", "json", str(dst)], capture_output=True, text=True)
    j = json.loads(p.stdout)
    w, h = j["streams"][0]["width"], j["streams"][0]["height"]
    items.append({
        "id": i, "file": str(dst).replace("public/", ""), "category": C[cat], "name": slug,
        "tags": [t.strip() for t in tags.split(",")], "when": when, "duration": round(float(j["format"]["duration"]), 1),
        "orientation": "вертикальное" if h > w else "горизонтальное", "size": f"{w}x{h}", "flags": flag_list,
        "source": "my", "origin": f"{v['src']} {v['date']}".strip(),
    })
Path("data/library.json").write_text(json.dumps({"_comment": "Каталог вставок: scripts/build_library.py. flags: sub=вшиты субтитры, wm=водяной знак, brand=виден бренд, lowres, private=внутренний чат, bars=чёрные поля обрезаны.", "items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(items), "вставок")
