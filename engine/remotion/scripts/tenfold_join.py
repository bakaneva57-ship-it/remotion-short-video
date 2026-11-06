"""Склейка нескольких клипов в один исходник ролика (7.11.2026): видео без пережатия + общая расшифровка со сдвигом времени.

Запуск из engine/remotion: python3 scripts/tenfold_join.py <код> <имя> <клип1.MOV> [<клип2.MOV> ...]
Расшифровка клипа берётся рядом с ним: <клип>-words.json (её делает «Разобрать» в Студии).
Результат: inbox/<код>/<имя>.MOV (один клип — ссылка, несколько — склейка concat -c copy) и data/<код>/<имя>.json —
дальше обычная подготовка `scripts/tenfold_prep.sh` (строка «<код> - <имя>»). Клипы должны быть одного формата (iPhone одной съёмки).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

code, name, clips = sys.argv[1], sys.argv[2], [Path(c).resolve() for c in sys.argv[3:]]
if not clips:
    sys.exit(__doc__)
inbox, data = Path("inbox") / code, Path("data") / code
inbox.mkdir(parents=True, exist_ok=True)
data.mkdir(parents=True, exist_ok=True)
out = inbox / f"{name}.MOV"


def duration(f: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


if out.exists() or out.is_symlink():
    out.unlink()
if len(clips) == 1:
    out.symlink_to(clips[0])
else:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        lst.write("".join(f"file '{c}'\n" for c in clips))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst.name,
                    "-c", "copy", "-map_metadata", "0", str(out)], check=True)
    Path(lst.name).unlink()

words, offset = [], 0.0
for c in clips:
    ms = round(offset * 1000)
    for w in json.loads(c.with_name(c.stem + "-words.json").read_text()):
        words.append({**w, **{k: w[k] + ms for k in ("startMs", "endMs", "timestampMs", "speechEndMs") if k in w}})
    offset += duration(c)
(data / f"{name}.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
print(f"{out}: {len(clips)} клип(ов), {offset:.1f} с, слов {len(words)}")
