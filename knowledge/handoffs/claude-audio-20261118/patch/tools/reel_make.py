#!/usr/bin/env python3
"""Ролик из исходника за 30 минут (architecture/reel-30min-v0.1.md): prep — папка, рецепт, вырез пауз, слова, места «что показать»; build — черновик в Студию.
Использование: python3 tools/reel_make.py prep <имя> <исходник> [исходник…]  |  build <имя> [--version "черновик 1"] [--title …]  |  sample <style:…> <имя образца> (снять состав стиля с её «Лучшего»)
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
sys.path.insert(0, str(HOME / "engine"))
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
    if not r.get("must"):  # 14.11 аудит: разбор стиля оставался текстом, в сборку шла только внешность → ролик «не туда»
        sys.exit(f"{style}: в рецепте нет состава ролика (must): заголовок, плотность вставок, музыка. Снять с её образца: "
                 f"python3 tools/reel_make.py sample {style} <имя образца>")
    return r


def sample(style: str, name: str) -> None:
    """Снять состав ролика с её образца («Лучший») и записать в рецепт стиля: числа берутся из плана образца, не руками."""
    import statistics
    p = json.loads((CLIPS / name / "01/plan.json").read_text(encoding="utf-8"))
    st = p.get("stickers", []) + p.get("inserts", [])
    f = HOME / "knowledge/recipes" / f"{style.removeprefix('style:')}.json"
    r = json.loads(f.read_text(encoding="utf-8"))
    r["must"] = {**r.get("must", {}), "sample": name, "measured": time.strftime("%Y-%m-%d"), "title": bool((p.get("title") or {}).get("text")),
                 "inserts_per_10s": round(len(st) / p["duration"] * 10, 1),
                 "insert_len_s": round(statistics.median(x["to"] - x["from"] for x in st), 1) if st else None,
                 "music": r.get("must", {}).get("music", bool(p.get("music")))}
    f.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{f.relative_to(HOME)} must:", json.dumps(r["must"], ensure_ascii=False))


def norm(rec: dict, d: Path) -> dict:
    """Сколько чего нужно этому ролику по составу стиля: длина после выреза пауз × плотность образца."""
    length = json.loads((d / "plan.json").read_text(encoding="utf-8"))["duration"]
    must = rec.get("must") or {}
    n = {"duration": round(length, 1), "need": round(length / 10 * must["inserts_per_10s"]) if must.get("inserts_per_10s") else None,
         "title": bool(must.get("title")), "music": must.get("music"), "sample": must.get("sample"), "style": rec.get("style")}
    (d / "norm.json").write_text(json.dumps(n, ensure_ascii=False, indent=1), encoding="utf-8")
    return n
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


def mono_fix(s: Path) -> str:
    """Петличка с iPhone пишет голос в один канал, второй пустой → ролик звучит в одно ухо (её правка 17.11).
    18.11: решение в engine/factory/audio_channels.py (окна по 0,1 с, а не среднее за 60 с). Настоящее стерео не трогаем;
    смешанный случай (канал мёртв только на части файла) — остановка, а не молчаливый успех."""
    from factory import audio_channels
    try:
        f = audio_channels.filter_for(s)
    except RuntimeError as e:
        sys.exit(str(e))
    return f + "," if f else ""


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
                 f"fps=30,setsar=1,format=yuv420p[v{i}];[{i}:a:0]{mono_fix(srcs[i])}aresample=48000[a{i}];" for i in range(n))
    fg += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    cmd += ["-filter_complex", fg, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-g", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    # стыки дублей (секунды в source.mp4): на них дорезка пауз режет до щелчка петлички впритык (её правило 14.11, tighten_pauses --joins)
    ends = [sum(dur(s) for s in srcs[:i + 1]) for i in range(n - 1)]
    (d / "joins.json").write_text(json.dumps([round(e, 2) for e in ends]), encoding="utf-8")
    if abs(dur(out) - sum(dur(s) for s in srcs)) > 1.0:
        sys.exit(f"source.mp4 по длине не сходится с исходниками — проверить {out}")
    from factory import audio_channels  # после экспорта: склейка дублей (concat) могла смешать моно и стерео
    audio_channels.gate(out, "source.mp4")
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
    n = norm(rec, d)
    print(f"СОСТАВ ПО СТИЛЮ: ролик {n['duration']} с → вставок нужно ~{n['need']} (образец «{n['sample']}»); заголовок "
          f"{'обязателен — предложить ей 3 варианта' if n['title'] else 'не нужен'}; музыка {'нужна' if n['music'] else 'нет'}")
    t = timing(d, "prep_done")
    print("ТЕКСТ:", " ".join(w["text"] for w in words))
    print("МЕСТА:", json.dumps(spots, ensure_ascii=False))
    print("ВРЕМЯ:", t)


def build(name: str, version: str, title: str | None, style: str | None = None, unapproved: bool = False) -> None:
    d = CLIPS / name / "01"
    nf = d / "norm.json"  # стиль ролика запоминает prep; без стиля не собираем — раньше молча брался разговорный рецепт (14.11)
    style = style or (json.loads(nf.read_text(encoding="utf-8")).get("style") if nf.is_file() else None)
    if not style:
        sys.exit(f"не знаю стиль ролика {name}: укажи --style style:… (список: tools/factory style list)")
    rec = recipe(style)
    timing(d, "build_start")
    m = json.loads((d / "montage.json").read_text(encoding="utf-8"))
    src = HOME / m["source"]
    if rec.get("must"):  # состав стиля — стоп до рендера (14.11: «Сервис» собрался без заголовка и с 8 наклейками из ~20)
        n, have = norm(rec, d), len(m.get("stickers") or []) + len(m.get("inserts") or []) + len(m.get("ins_extra") or [])
        miss = ([f"нет заголовка (montage.json → title; в стиле он обязателен)"] if n["title"] and not m.get("title") else []) \
            + ([f"вставок {have}, по образцу «{n['sample']}» на {n['duration']} с нужно ~{n['need']} (не меньше {round(n['need'] * 0.7)})"]
               if n["need"] and have < round(n["need"] * 0.7) else []) \
            + (["нет музыки (в стиле она нужна)"] if n["music"] and not m.get("music") else [])
        if miss:
            sys.exit("не собираю — ролик не дотягивает до состава стиля: " + "; ".join(miss))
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
    ap.add_argument("cmd", choices=["prep", "build", "sample"])
    ap.add_argument("arg", help="prep, build: имя ролика; sample: стиль (style:…), следом имя ролика-образца")
    ap.add_argument("srcs", nargs="*", type=Path, help="prep: исходники по порядку (iPhone можно как есть)")
    ap.add_argument("--version", default="черновик 1")
    ap.add_argument("--title")
    ap.add_argument("--style", help="style:… — если не стиль рецепта (Ультра, Девчачий)")
    ap.add_argument("--unapproved", action="store_true", help="собрать без её ответов по вставкам (метка «не согласовано»)")
    a = ap.parse_args()
    if a.cmd == "sample":
        sample(a.arg, str(a.srcs[0]))
    elif a.cmd == "prep":
        prep(a.srcs, a.arg, a.style)
    else:
        build(a.arg, a.version, a.title, a.style, a.unapproved)
