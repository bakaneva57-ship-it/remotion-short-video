"""Пересобирает public/<имя>-cut.mp4 из кусков src/data/cuts.ts с мягкими звуковыми стыками (без щелчков на склейках).

    python3 -I scripts/rebuild_cut_smooth.py <имя> [мс_затухания=12]

Каждый кусок получает короткое нарастание и затухание звука (по умолчанию 12 мс), видео склеивается как есть.
Очистку голоса берёт ту же, что make_cuts.py (models/voice-chain.txt). Нужен после ручной подрезки пауз.
"""
import json, re, subprocess, sys
from pathlib import Path

name = sys.argv[1]
fade = (float(sys.argv[2]) if len(sys.argv) > 2 else 12) / 1000
body = re.search(rf'  "{re.escape(name)}": (\[.*\]),\n', Path("src/data/cuts.ts").read_text(encoding="utf-8")).group(1)
segs = json.loads(body)
chain = ",".join(l.strip() for l in Path("models/voice-chain.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#"))
parts, labels = [], ""
for i, (a, b) in enumerate(segs):
    d = b - a
    parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
    parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d={fade},afade=t=out:st={max(0, d - fade):.3f}:d={fade}[a{i}]")
    labels += f"[v{i}][a{i}]"
graph = ";".join(parts) + f";{labels}concat=n={len(segs)}:v=1:a=1[v][araw];[araw]{chain}[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"public/{name}.mp4", "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "30", "-r", "30", "-c:a", "aac", "-b:a", "192k",
                f"public/{name}-cut.mp4"], check=True)
print(f"public/{name}-cut.mp4: {len(segs)} кусков, затухание {fade * 1000:.0f} мс")
