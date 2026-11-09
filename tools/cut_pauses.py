#!/usr/bin/env python3
"""Вырезает длинные паузы из ролика: тишину дольше --min (2 с) сокращает до --keep (0,4 с); тишину в самом конце срезает.
Использование: python3 tools/cut_pauses.py <вход.mp4> <выход.mp4> [--min 1.8] [--keep 0.4]"""
import argparse
import re
import subprocess
import sys

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--min", type=float, default=1.8)
ap.add_argument("--keep", type=float, default=0.4)
ap.add_argument("--db", default="-35dB")
a = ap.parse_args()

log = subprocess.run(["ffmpeg", "-i", a.src, "-af", f"silencedetect=n={a.db}:d={a.min}", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log)
dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
if len(starts) > len(ends):  # тишина до самого конца файла
    ends.append(dur)
segs, pos = [], 0.0
for s, e in zip(starts, ends):
    if e >= dur - 0.05:  # хвост: оставляем только конец реплики
        segs.append((pos, min(s + 0.3, dur)))
        pos = dur
        break
    segs.append((pos, s + a.keep))
    pos = e
if pos < dur:
    segs.append((pos, dur))
cut = sum(e - s for s, e in zip(starts, ends)) - len(starts) * a.keep
parts = "".join(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS[a{i}];"
                for i, (s, e) in enumerate(segs))
cat = "".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-filter_complex", parts + cat, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "19", "-preset", "fast", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", a.dst], check=True)
print(f"пауз: {len(starts)}, длина {dur:.1f} -> {sum(e - s for s, e in segs):.1f} с", file=sys.stdout)
