#!/usr/bin/env python3
# запускать Python-ом завода (нужен jsonschema): engine/remotion/.venv/bin/python tools/final_render.py …
"""Чистовой рендер для выкладки: 1080×1920, ~10 Мбит/с, −14 LUFS → ~/Movies/Ролики/ЧИСТОВЫЕ/ (ловушка 11.11 «выдаётся черновик»).

Ролики и нарезки «ЭТОТ» собираются композицией Etot-Clip из props.json папки момента:
  engine/remotion/.venv/bin/python tools/final_render.py tfscripts 1 --video video:dadaria-reels/tf-scripts --name tf-scripts
  engine/remotion/.venv/bin/python tools/final_render.py dmqlbk4awmg 1                     # нарезка пастора → ЧИСТОВЫЕ/нарезка/нарезка-01.mp4
С --video чистовик записывается в Базу (video.version_rendered, kind=final) — «Скачать» в Студии отдаёт только его.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
REM = HOME / "engine" / "remotion"
RENDERS = Path.home() / "Movies" / "Ролики"
FINAL = RENDERS / "ЧИСТОВЫЕ"
BITRATE = "10M"


def probe(f: Path) -> tuple[int, int, float]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=bit_rate",
                          "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    return s["width"], s["height"], int(j["format"]["bit_rate"]) / 1e6


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", help="папка источника в media/clip-inserts (tfscripts, dmqlbk4awmg, P5ZE89AvV8w…)")
    ap.add_argument("n", type=int)
    ap.add_argument("--video", help="video:<проект>/<ролик> — записать чистовик в Базу")
    ap.add_argument("--name", help="имя файла без .mp4")
    ap.add_argument("--port", type=int, default=3400)
    a = ap.parse_args()
    d = HOME / "projects/dadaria-reels/media/clip-inserts" / a.src / f"{a.n:02d}"
    props = d / "props.json"
    if not props.is_file():
        sys.exit(f"нет {props}")
    if a.video:
        out = FINAL / f"{a.name or a.video.split('/')[-1]}.mp4"
    else:  # нарезка: имя как у черновика, без «-ЭТОТ» (у пастора без источника, у остальных с ним)
        tag = "" if a.src.lower() == "dmqlbk4awmg" else a.src.lower() + "-"
        out = FINAL / "нарезка" / f"нарезка-{tag}{a.n:02d}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_name("_raw-" + out.name)
    r = subprocess.run(["npx", "remotion", "render", "Etot-Clip", str(raw), f"--props={props}", "--concurrency=2", f"--port={a.port}",
                        f"--video-bitrate={BITRATE}", "--timeout=600000"], cwd=REM)
    if r.returncode:
        sys.exit(f"рендер упал, код {r.returncode}")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    if r.returncode:
        sys.exit("ffmpeg (громкость) упал")
    raw.unlink()
    w, h, mb = probe(out)
    if (w, h) != (1080, 1920) or mb < 8:
        sys.exit(f"не чистовое качество: {w}×{h}, {mb:.1f} Мбит/с — {out}")
    if a.video:
        sys.path.insert(0, str(HOME / "engine"))
        from factory import events as E
        E.emit("video.version_rendered", a.video, {"version": "чистовой", "path": str(out), "kind": "final",
                                                   "plan_path": str((d / "plan.json").relative_to(HOME)), "note": f"{w}×{h}, {mb:.1f} Мбит/с, −14 LUFS"}, actor="claude", source="tools/final_render.py")
    print(f"готово: {out} ({w}×{h}, {mb:.1f} Мбит/с)")


if __name__ == "__main__":
    main()
