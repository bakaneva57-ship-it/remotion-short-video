"""Нарезка исходника «как Ната»: клипы склеиваются подряд, паузы вырезаются по детектору речи (Silero VAD).

Запуск (из корня проекта; другая папка проекта: CUT_DIR=b1 перед командой):
    .venv/bin/python -I scripts/make_nata_cut.py proba IMG_8827 IMG_8828 IMG_8833 IMG_8834

Берёт inbox/nata/<клип>.MOV. Границы только по VAD: по словам GigaAM нельзя (число «двенадцать миллионов долларов»
распознаётся как «$12 млн» с заниженным концом, нарезка отрезала «долларов», 28.10.2026).
Пишет public/nata/<имя>-cut.mp4 (1080x1920, голос очищен цепочкой для улицы)
и public/nata/<имя>-segments.json: куски [клип, начало, конец, начало в ролике] для смены плана на стыках.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

VAD_MIN_SILENCE_MS = 250  # паузу короче этого не режем
VAD_PAD_MS = 60  # запас вокруг речи
FADE_SEC = 0.012  # затухание звука на краях куска (без щелчков)


import os

DIR = os.environ.get("CUT_DIR", "nata")  # папка проекта: inbox/<DIR>, data/<DIR>, public/<DIR>
EDITS = Path(os.environ.get("EDITS_FILE", f"data/{DIR}/edits.json"))  # вырезы внутри клипов: повторы и оговорки


def subtract(segments: list[list[float]], cuts: list[list[float]]) -> list[list[float]]:
    for lo, hi in cuts:
        result = []
        for a, b in segments:
            if b <= lo or a >= hi:
                result.append([a, b])
                continue
            if a < lo:
                result.append([a, lo])
            if b > hi:
                result.append([hi, b])
        segments = result
    return [s for s in segments if s[1] - s[0] > 0.08]


def segments_for(clip: str) -> list[list[float]]:
    out = subprocess.run(
        [".venv/bin/python", "scripts/vad_segments.py", f"inbox/{DIR}/{clip}.MOV", str(VAD_MIN_SILENCE_MS), str(VAD_PAD_MS)],
        capture_output=True, text=True, check=True,
    )
    segments = [[round(a, 3), round(b, 3)] for a, b in json.loads(out.stdout.strip().splitlines()[-1])]
    edits = json.loads(EDITS.read_text(encoding="utf-8")) if EDITS.exists() else {}
    return subtract(segments, edits.get(clip, []))


def main() -> None:
    name, clips = sys.argv[1], sys.argv[2:]
    chain = Path("models/voice-chain-outdoor.txt").read_text(encoding="utf-8").strip()
    inputs, parts, labels, plan = [], [], [], []
    cursor = 0.0
    n = 0
    for clip_index, clip in enumerate(clips):
        inputs += ["-i", f"inbox/{DIR}/{clip}.MOV"]
        for start, end in segments_for(clip):
            length = end - start
            parts.append(
                f"[{clip_index}:v]trim=start={start}:end={end},setpts=PTS-STARTPTS,fps=30,"
                f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[v{n}];"
                f"[{clip_index}:a:0]atrim=start={start}:end={end},asetpts=PTS-STARTPTS,"
                f"afade=t=in:st=0:d={FADE_SEC},afade=t=out:st={max(0.0, length - FADE_SEC):.3f}:d={FADE_SEC}[a{n}]"
            )
            labels.append(f"[v{n}][a{n}]")
            plan.append({"clip": clip, "start": start, "end": end, "at": round(cursor, 3)})
            cursor += length
            n += 1
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={n}:v=1:a=1[v][araw];[araw]{chain}[a]"
    out = Path(f"public/{DIR}/{name}-cut.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "30", "-keyint_min", "30",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", str(out)],
        check=True,
    )
    Path(f"public/{DIR}/{name}-segments.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{out}: {n} кусков, {cursor:.2f} с")


if __name__ == "__main__":
    main()
