#!/usr/bin/env python3
"""Вырезает конкретные паузы из без-пауз.mp4 по списку timestamps из Проверяющего.
Использование: python3 tools/fix_voice_gaps.py <вход.mp4> <выход.mp4> --gaps "12.12:0.44,42.56:0.38,..."
  --gaps — список "время:длина" через запятую (из отчёта Проверяющего voice_gaps)
  --keep — сколько секунд тишины оставить на месте паузы (default 0.08)
"""
import argparse, subprocess, sys, os, tempfile, json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--gaps", required=True, help="список time:duration через запятую")
ap.add_argument("--keep", type=float, default=0.08)
a = ap.parse_args()

# Длительность входного файла
dur_raw = subprocess.run(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src],
    capture_output=True, text=True, check=True
).stdout.strip()
total_dur = float(dur_raw)

# Парсим паузы
pauses = []
for item in a.gaps.split(","):
    item = item.strip()
    if not item:
        continue
    t, d = item.split(":")
    pauses.append((float(t), float(d)))
pauses.sort(key=lambda x: x[0])

# Строим список сегментов для сохранения
# Для каждой паузы: оставляем keep/2 секунд с начала паузы, остальное режем
segs = []
cursor = 0.0
for start, dur in pauses:
    keep_end = start + a.keep / 2  # конец "тихого" начала паузы
    cut_start = start + a.keep / 2  # начало вырезаемой части
    cut_end = start + dur  # конец паузы

    if cursor < keep_end:
        segs.append((cursor, keep_end))
    cursor = cut_end

# Добавляем хвост
if cursor < total_dur:
    segs.append((cursor, total_dur))

print(f"Вырежем: {len(pauses)} пауз, {sum(d - a.keep/2 for _, d in pauses):.2f}s. Сегментов: {len(segs)}")

# Создаём ffconcat файл
tmp = Path(tempfile.mktemp(suffix=".txt"))
lines = ["ffconcat version 1.0"]
for s, e in segs:
    if e <= s:
        continue
    lines.append(f"file '{Path(a.src).resolve()}'")
    lines.append(f"inpoint {s:.6f}")
    lines.append(f"outpoint {e:.6f}")
tmp.write_text("\n".join(lines))

# Concat
result = subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
     "-i", str(tmp), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", a.dst],
    capture_output=True, text=True
)
tmp.unlink(missing_ok=True)

if result.returncode != 0:
    print("ОШИБКА ffmpeg:", result.stderr[-500:], file=sys.stderr)
    sys.exit(1)

new_dur = float(subprocess.run(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.dst],
    capture_output=True, text=True, check=True
).stdout.strip())
print(f"Готово: {a.src} ({total_dur:.1f}s) → {a.dst} ({new_dur:.1f}s), вырезано {total_dur-new_dur:.2f}s")
