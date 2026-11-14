#!/usr/bin/env python3
"""Ролик из исходника за 30 минут (architecture/reel-30min-v0.1.md): prep — папка, рецепт, вырез пауз, слова, места «что показать»; build — черновик в Студию.
Использование: python3 tools/reel_make.py prep <имя> <исходник> [исходник…]  |  python3 tools/reel_make.py build <имя> [--version "черновик 1"] [--title …]
Данные: projects/dadaria-reels/media/clip-inserts/<имя>/01/ (montage.json, words.json, spots.json, timing.json)."""
from __future__ import annotations
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / "engine/remotion/scripts"))
from paths import RENDERS  # noqa: E402
RECIPE = HOME / "knowledge/recipes/razgovornyi.json"  # рецепт «Подкастного»; другие стили — knowledge/recipes/<стиль>.json (14.11)


def recipe(style: str | None) -> dict:
    """Рецепт по стилю. Её разбор 14.11: всё выходило «разговорным», потому что рецепт был один — молча не подставляем."""
    if not style or style == "style:podkastnyi":
        return json.loads(RECIPE.read_text(encoding="utf-8"))
    f = HOME / "knowledge/recipes" / f"{style.removeprefix('style:')}.json"
    if not f.is_file():
        sys.exit(f"нет рецепта {f.relative_to(HOME)} для {style}: сначала рецепт из разбора стиля (knowledge/styles/), не разговорный")
    r = json.loads(f.read_text(encoding="utf-8"))
    if r.get("needs_engine"):
        sys.exit(f"{style}: движку не хватает {r['needs_engine']} — сначала доработка (см. _about рецепта)")
    return r
CLIPS = HOME / "projects/dadaria-reels/media/clip-inserts"
OUT = RENDERS / "ЧЕРНОВИКИ/нарезка"


def dur(f: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True, check=True).stdout)


def timing(d: Path, key: str) -> dict:
    f = d / "timing.json"
    t = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    t[key] = time.strftime("%Y-%m-%dT%H:%M:%S")
    f.write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    return t


def normalize(srcs: list[Path], d: Path) -> Path:
    """Исходники с iPhone (HEVC, 60 к/с, несколько файлов) → один source.mp4: H.264 30 к/с через libx264.
    Только libx264: h264_videotoolbox на HEVC с iPhone дал битый файл (pitfalls, 14.11)."""
    out = d / "source.mp4"
    if out.is_file() and out.stat().st_mtime > max(s.stat().st_mtime for s in srcs):
        return out
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for s in srcs:
        cmd += ["-i", str(s)]
    n = len(srcs)
    fg = "".join(f"[{i}:v:0]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,"
                 f"fps=30,setsar=1,format=yuv420p[v{i}];[{i}:a:0]aresample=48000[a{i}];" for i in range(n))
    fg += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    cmd += ["-filter_complex", fg, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-g", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    if abs(dur(out) - sum(dur(s) for s in srcs)) > 1.0:
        sys.exit(f"source.mp4 по длине не сходится с исходниками — проверить {out}")
    return out


def prep(srcs: list[Path], name: str, style: str | None = None) -> None:
    rec = recipe(style)
    d = CLIPS / name / "01"
    d.mkdir(parents=True, exist_ok=True)
    timing(d, "prep_start")
    src = normalize(srcs, d)
    mf = d / "montage.json"
    m = json.loads(mf.read_text(encoding="utf-8")) if mf.is_file() else {}
    m = {**rec["montage"], **m, "source": str(src.resolve().relative_to(HOME))}
    mf.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    subprocess.run([sys.executable, str(HOME / "tools/etot_build.py"), name, "1", "0", f"{dur(src):.2f}", "--plan-only"], check=True)
    words = json.loads((d / "words.json").read_text(encoding="utf-8"))
    low = [w["text"].strip().lower() for w in words]
    spots, seen = [], set()
    for i in range(len(words)):
        frag = " ".join(low[i:i + 2])
        for key in rec["spots"]:
            if (frag.startswith(key) or low[i].startswith(key)) and key not in seen:
                seen.add(key)
                spots.append({"at": round(words[i]["startMs"] / 1000, 2), "key": key,
                              "phrase": " ".join(w["text"] for w in words[max(0, i - 3):i + 5])})
    (d / "spots.json").write_text(json.dumps(spots, ensure_ascii=False, indent=1), encoding="utf-8")
    t = timing(d, "prep_done")
    print("ТЕКСТ:", " ".join(w["text"] for w in words))
    print("МЕСТА:", json.dumps(spots, ensure_ascii=False))
    print("ВРЕМЯ:", t)


def build(name: str, version: str, title: str | None, style: str | None = None, unapproved: bool = False) -> None:
    rec = recipe(style)
    d = CLIPS / name / "01"
    timing(d, "build_start")
    src = HOME / json.loads((d / "montage.json").read_text(encoding="utf-8"))["source"]
    subprocess.run([sys.executable, str(HOME / "tools/etot_build.py"), name, "1", "0", f"{dur(src):.2f}", *(["--unapproved"] if unapproved else [])], check=True,
                   env={**os.environ, "ETOT_DRAFT": "1"})
    out = OUT / f"нарезка-{name.lower()}-01-ЭТОТ.mp4"
    vdir = HOME / "projects/dadaria-reels/videos" / name
    vdir.mkdir(parents=True, exist_ok=True)
    cmd = [str(HOME / "tools/factory"), "video", "draft", str(out), "--video", f"video:dadaria-reels/{name}", "--style", style or rec["style"],
           "--version", version, "--plan", str(d / "plan.json")]
    subprocess.run(cmd + (["--title", title] if title else []), check=True)
    t = timing(d, "build_done")
    print("ВРЕМЯ:", t)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prep", "build"])
    ap.add_argument("arg", help="prep: имя ролика; build: имя ролика")
    ap.add_argument("srcs", nargs="*", type=Path, help="prep: исходники по порядку (iPhone можно как есть)")
    ap.add_argument("--version", default="черновик 1")
    ap.add_argument("--title")
    ap.add_argument("--style", help="style:… — если не стиль рецепта (Ультра, Девчачий)")
    ap.add_argument("--unapproved", action="store_true", help="собрать без её ответов по вставкам (метка «не согласовано»)")
    a = ap.parse_args()
    prep(a.srcs, a.arg, a.style) if a.cmd == "prep" else build(a.arg, a.version, a.title, a.style, a.unapproved)
