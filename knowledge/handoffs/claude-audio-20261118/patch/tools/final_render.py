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


def restore_public(src: str, n: int, d: Path, props: Path) -> None:
    """Промежуточные файлы нарезки в public/etot чистятся после работы — вернуть их из черновиков сборки (монтаж тот же)."""
    import shutil
    plan = json.loads(props.read_text(encoding="utf-8"))["plan"]
    pub = REM / "public" / Path(plan["video"]).parent
    base = pub / "base.mp4"
    if not base.is_file():
        tag = "" if src.lower() == "dmqlbk4awmg" else src.lower() + "-"
        made = RENDERS / "ЧЕРНОВИКИ" / "нарезка" / f"нарезка-{tag}{n:02d}-вариант-Б-без-пауз.mp4"
        if not made.is_file():
            sys.exit(f"нет основы {made}")
        pub.mkdir(parents=True, exist_ok=True)
        shutil.copy(made, base)
    for x in plan.get("inserts", []):
        f = REM / "public" / x["src"]
        if not f.is_file():
            if not (d / f.name).is_file():
                sys.exit(f"нет вставки {d / f.name}")
            f.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(d / f.name, f)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?", help="папка источника в media/clip-inserts (tfscripts, dmqlbk4awmg, P5ZE89AvV8w…)")
    ap.add_argument("n", type=int, nargs="?")
    ap.add_argument("--comp", help="готовая композиция Remotion (Tenfold-Blog, Tenfold-tf-feed…) вместо папки нарезки; нужен --video")
    ap.add_argument("--video", help="video:<проект>/<ролик> — записать чистовик в Базу")
    ap.add_argument("--name", help="имя файла без .mp4")
    ap.add_argument("--port", type=int, default=3400)
    a = ap.parse_args()
    if a.comp:
        d, props = None, None
    else:
        d = HOME / "projects/dadaria-reels/media/clip-inserts" / a.src / f"{a.n:02d}"
        props = d / "props.json"
        if not props.is_file():
            sys.exit(f"нет {props}")
        # ловушка 16.11: чистовик собирался из старого props.json, а одобренная версия лежала в props-<имя>.json
        newer = [f.name for f in d.glob("props-*.json") if not f.stem.endswith("-old") and f.stat().st_mtime > props.stat().st_mtime + 60]
        if newer:
            sys.exit(f"есть сборка новее props.json: {', '.join(newer)} — скопируйте одобренную версию в props.json (pitfalls 16.11)")
        restore_public(a.src, a.n, d, props)
    if a.video:
        out = FINAL / f"{a.name or a.video.split('/')[-1]}.mp4"
    else:  # нарезка: имя как у черновика, без «-ЭТОТ» (у пастора без источника, у остальных с ним)
        tag = "" if a.src.lower() == "dmqlbk4awmg" else a.src.lower() + "-"
        out = FINAL / "нарезка" / f"нарезка-{tag}{a.n:02d}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_name("_raw-" + out.name)
    from heat_guard import wait_ok  # t-heat-guard (15.11): ждать зарядку, без перегрева, без второго рендера
    wait_ok(kind="final")  # 17.11: чистовик пропускает черновики вперёд
    r = subprocess.run(["npx", "remotion", "render", a.comp or "Etot-Clip", str(raw), *([] if a.comp else [f"--props={props}"]), "--concurrency=2", f"--port={a.port}",
                        f"--video-bitrate={BITRATE}", "--timeout=600000"], cwd=REM)
    if r.returncode:
        sys.exit(f"рендер упал, код {r.returncode}")
    # t-mono-audio 18.11: проверяем Remotion-вывод на мёртвый канал; исправляем до loudnorm (Музыка в обоих каналах ≠ голос в обоих)
    sys.path.insert(0, str(HOME / "tools"))
    from audio_check import balance_filter as _audio_bf  # noqa: E402
    _afix = _audio_bf(raw)
    _af_chain = (_afix + "," if _afix else "") + "loudnorm=I=-14:TP=-1.5:LRA=11"
    if _afix:
        print(f"⚠ mono-fix: один канал мёртв, исправляем до loudnorm (filter: {_afix})")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", _af_chain, "-c:v", "copy",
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
                                                   "plan_path": str((d / "plan.json").relative_to(HOME)) if d else f"composition:{a.comp}", "note": f"{w}×{h}, {mb:.1f} Мбит/с, −14 LUFS"}, actor="claude", source="tools/final_render.py")
    print(f"готово: {out} ({w}×{h}, {mb:.1f} Мбит/с)")


if __name__ == "__main__":
    main()
