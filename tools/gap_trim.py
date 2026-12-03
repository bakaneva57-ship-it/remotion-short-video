#!/usr/bin/env python3
"""Дорезает остаточные паузы по той же мерке, что у Проверяющего (voice_gaps, engine/factory/critic.py): тишина между словами.
Использование: gap_trim.py <вход.mp4> <выход.mp4> [--min 0.30] [--keep 0.08]
Находит участки тишины >= --min с и вырезает их середину, оставляя --keep с (по половине с краёв). Слова не трогаются:
режется только то, что Проверяющий уже считает тишиной. Печатает, сколько вырезано (20.11.2026, её правило «паузы 0»)."""
import argparse
import subprocess
import sys

import numpy as np


def gaps(path, min_s):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768
    win = 320
    n = a.size // win
    db = 20 * np.log10(np.sqrt((a[: n * win].reshape(n, win) ** 2).mean(axis=1)) + 1e-9)
    loud = db > np.percentile(db, 90) - 21
    speech, i = loud.copy(), 0
    while i < n:
        if loud[i]:
            j = i
            while j < n and loud[j]:
                j += 1
            if j - i < 3:
                speech[i:j] = False
            i = j
        else:
            i += 1
    out, i = [], 0
    while i < n:
        if not speech[i]:
            j = i
            while j < n and not speech[j]:
                j += 1
            if (j - i) * 0.02 >= min_s and i > 0 and j < n:  # начало и конец ролика не трогаем здесь
                out.append((i * 0.02, j * 0.02))
            i = j
        else:
            i += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--min", type=float, default=0.30)
    ap.add_argument("--keep", type=float, default=0.08)
    a = ap.parse_args()
    g = gaps(a.src, a.min)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout)
    segs, t = [], 0.0
    for s, e in g:
        cs, ce = s + a.keep / 2, e - a.keep / 2
        if ce - cs < 0.03:
            continue
        segs.append((t, cs))
        t = ce
    segs.append((t, dur))
    print(f"пауз {len(g)}, вырезано {sum(e - s for s, e in g) - a.keep * len(g):.2f} с", [round(s, 2) for s, _ in g])
    parts = "".join(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={max(0, e - s - 0.006):.3f}:d=0.006[a{i}];" for i, (s, e) in enumerate(segs))
    cat = "".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-filter_complex", parts + cat, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", a.dst], check=True)


if __name__ == "__main__":
    sys.exit(main())
