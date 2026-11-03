"""Дорезает все паузы в уже нарезанном ролике (правило пользователя 28.10.2026: «паузы даже в микросекунды убирать везде, всегда»).

Запуск (из корня проекта):
    .venv/bin/python -I scripts/tighten_pauses.py public/nata/full-graded.mp4 public/nata/full-tight.mp4 public/nata/full-tight.json

Почему не silencedetect и не VAD: в паузах тишина (-50…-70 дБ), но в ней щелчки петлички (-30…-45 дБ, 20–50 мс),
из-за них пауза не считается тишиной. Здесь громкость считается окнами по 20 мс: речь = громче SPEECH_DB
не меньше MIN_SPEECH_SEC подряд (щелчки короче отбрасываются). Пауза от MIN_PAUSE_SEC вырезается, по краям
остаётся по KEEP_SEC. Хвост и начало ролика без речи тоже режутся.
JSON: [[начало, конец], ...] оставленные куски в секундах входного файла, по нему пересчитываются тайминги плана.
--words <расшифровка входного файла>: внутри слов GigaAM порог речи -50 дБ вместо -36 (иначе тихо сказанные «мы», «в контенте»
срезались как тишина, 28.10.2026). Целиком слово речью не считаем: границы слов GigaAM захватывают паузы (ролик Жана 149 → 157 с).
"""

from __future__ import annotations

import json
import subprocess
import sys

import numpy as np

SR = 16000
WIN = 0.02
SPEECH_DB = -36
WORD_SPEECH_DB = -50  # внутри слова из расшифровки порог ниже: тихое слово (-40…-48 дБ) остаётся, тишина (-55…-70) режется
MIN_SPEECH_SEC = 0.06
MIN_PAUSE_SEC = 0.12
KEEP_SEC = 0.04
FADE_SEC = 0.012


def frame_db(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = int(len(audio) / (SR * WIN))
    frames = audio[: int(n * SR * WIN)].reshape(n, -1)
    return 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-9)


def speech_mask(db: np.ndarray, in_word: np.ndarray | None = None) -> np.ndarray:
    n = len(db)
    loud = db > SPEECH_DB
    if in_word is not None:
        loud = loud | (in_word & (db > WORD_SPEECH_DB))
    # короткие всплески (щелчки) не речь
    mask = loud.copy()
    i = 0
    while i < n:
        if loud[i]:
            j = i
            while j < n and loud[j]:
                j += 1
            if (j - i) * WIN < MIN_SPEECH_SEC:
                mask[i:j] = False
            i = j
        else:
            i += 1
    return mask


def word_spans(n: int, words_path: str) -> np.ndarray:
    words = json.load(open(words_path, encoding="utf-8"))
    out = np.zeros(n, dtype=bool)
    for w in words:
        a = max(0, int((w["startMs"] / 1000 - 0.02) / WIN))
        b = min(n, int((w.get("speechEndMs", w["endMs"]) / 1000 + 0.04) / WIN) + 1)
        out[a:b] = True
    return out


def kept_segments(mask: np.ndarray, duration: float) -> list[list[float]]:
    speech = []
    i, n = 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]:
                j += 1
            speech.append([i * WIN, j * WIN])
            i = j
        else:
            i += 1
    merged: list[list[float]] = []
    for a, b in speech:
        if merged and a - merged[-1][1] < MIN_PAUSE_SEC:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    return [[round(max(0.0, a - KEEP_SEC), 3), round(min(duration, b + KEEP_SEC), 3)] for a, b in merged]


def main(src: str, dst: str, plan: str, reuse: bool = False, words: str | None = None) -> None:
    """reuse: взять готовые куски из plan (тот же ролик, перерисованная картинка), а не считать заново."""
    duration = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                                    capture_output=True, text=True, check=True).stdout)
    if reuse:
        segments = json.load(open(plan, encoding="utf-8"))
    else:
        db = frame_db(src)
        mask = speech_mask(db, word_spans(len(db), words) if words else None)
        segments = kept_segments(mask, duration)
    parts, labels = [], []
    for k, (a, b) in enumerate(segments):
        parts.append(
            f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{k}];"
            f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:st=0:d={FADE_SEC},"
            f"afade=t=out:st={max(0.0, b - a - FADE_SEC):.3f}:d={FADE_SEC}[a{k}]"
        )
        labels.append(f"[v{k}][a{k}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(segments)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", "-keyint_min", "30",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", dst], check=True)
    if not reuse:
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump(segments, fh)
    kept = sum(b - a for a, b in segments)
    print(f"{dst}: {len(segments)} кусков, {duration:.2f} → {kept:.2f} с")


if __name__ == "__main__":
    args = sys.argv[1:]
    words_arg = args[args.index("--words") + 1] if "--words" in args else None
    main(args[0], args[1], args[2], "--reuse" in args, words_arg)
