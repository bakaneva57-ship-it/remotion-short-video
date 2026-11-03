"""Находит паузы в видео и записывает список оставляемых кусков в src/data/cuts.ts.

Запуск (из корня проекта):
    python3 scripts/make_cuts.py s8343 s8344 ...    # имена файлов public/<имя>.mp4

Remotion не режет файл: он проигрывает только оставленные куски подряд,
а субтитры и вставки сдвигает на удалённое время (см. src/cuts.ts).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

NOISE_DB = -32
MIN_SILENCE_SEC = 0.28  # короче этого не режем
EDGE_PAD_SEC = 0.06  # оставляем с каждой стороны паузы, чтобы речь не обрывалась
MIN_CUT_SEC = 0.12  # вырезаем только то, что действительно сокращает паузу


def duration_of(video: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return float(out)


def detect_silences(video: Path, duration: float, noise_db: float = NOISE_DB, min_silence: float = MIN_SILENCE_SEC) -> list[tuple[float, float]]:
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(video),
            "-af", f"silencedetect=noise={noise_db}dB:d={min_silence}",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    starts = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", proc.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", proc.stderr)]
    pairs = []
    for index, start in enumerate(starts):
        end = ends[index] if index < len(ends) else duration
        pairs.append((start, end))
    return pairs


LEAD_SEC = 0.15  # запас перед первым словом фразы
TAIL_SEC = 0.12  # запас после последнего слова (конец слова в расшифровке уже с запасом ~0,25 с)
WORD_GAP_SEC = 0.3  # пауза между словами длиннее этого (по расшифровке) вырезается


def transcript_segments(name: str, duration: float) -> list[list[float]] | None:
    """Куски речи по словам расшифровки public/<имя>.json. Надёжнее, чем по уровню звука:
    не зависит от шума на фоне (улица, ветер)."""
    path = Path("public") / f"{name}.json"
    if not path.exists():
        return None
    words = json.loads(path.read_text(encoding="utf-8"))
    if not words:
        return None
    spans: list[list[float]] = []
    for word in words:
        start = word["startMs"] / 1000
        # speechEndMs: настоящий конец речи слова (endMs растянут до следующего слова и скрывает паузы)
        end = word.get("speechEndMs", word["endMs"]) / 1000
        if spans and start - spans[-1][1] < WORD_GAP_SEC:
            spans[-1][1] = max(spans[-1][1], end)
        else:
            spans.append([start, end])
    segments: list[list[float]] = []
    for start, end in spans:
        piece = [max(0.0, start - LEAD_SEC), min(duration, end + TAIL_SEC)]
        if segments and piece[0] <= segments[-1][1]:
            segments[-1][1] = piece[1]
        else:
            segments.append(piece)
    return [[round(a, 3), round(b, 3)] for a, b in segments]


def kept_segments(duration: float, silences: list[tuple[float, float]], edge_pad: float = EDGE_PAD_SEC) -> list[list[float]]:
    segments: list[list[float]] = []
    pos = 0.0
    for start, end in silences:
        cut_from = start + edge_pad if start > 0.01 else 0.0
        cut_to = end - edge_pad if end < duration - 0.01 else duration
        if cut_to - cut_from < MIN_CUT_SEC:
            continue
        if cut_from > pos:
            segments.append([round(pos, 3), round(cut_from, 3)])
        pos = cut_to
    if pos < duration - 0.01:
        segments.append([round(pos, 3), round(duration, 3)])
    return segments


MIN_SEGMENT_SEC = 0.4  # куски короче не оставляем: на них картинка «мелькает» (склеиваем с соседним)


def merge_short(segments: list[list[float]]) -> list[list[float]]:
    """Если оставленный кусок короче MIN_SEGMENT_SEC, склеиваем его с тем соседом, до которого пауза короче
    (короткая пауза остаётся, длинная вырезается). Так микро-куски не мелькают, а лишних пауз не появляется."""
    segs = [list(x) for x in segments]
    while True:
        short = next((i for i, x in enumerate(segs) if (x[1] - x[0]) < MIN_SEGMENT_SEC and len(segs) > 1), None)
        if short is None:
            return segs
        gap_prev = segs[short][0] - segs[short - 1][1] if short > 0 else float("inf")
        gap_next = segs[short + 1][0] - segs[short][1] if short < len(segs) - 1 else float("inf")
        if gap_prev <= gap_next:
            segs[short - 1][1] = segs[short][1]
        else:
            segs[short + 1][0] = segs[short][0]
        del segs[short]


def voice_chain() -> str:
    """Очистка голоса (шум, щелчки, тембр, ровная громкость): цепочка лежит в models/voice-chain.txt.
    Отключить: VOICE_CLEAN=0."""
    chain = Path("models/voice-chain.txt")
    if os.environ.get("VOICE_CLEAN") == "0" or not chain.exists():
        return "anull"
    return chain.read_text(encoding="utf-8").strip()


def render_cut_video(name: str, segments: list[list[float]]) -> None:
    """Склеивает оставленные куски в один файл public/<имя>-cut.mp4: проигрывается без стыков-загрузок.
    На краях кусков звук затухает на 12 мс, чтобы не было щелчков."""
    fade = 0.012
    parts = []
    labels = []
    for index, (start, end) in enumerate(segments):
        length = end - start
        parts.append(
            f"[0:v]trim=start={start}:end={end},setpts=PTS-STARTPTS,fps=30[v{index}];"
            f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d={fade},afade=t=out:st={max(0.0, length - fade):.3f}:d={fade}[a{index}]"
        )
        labels.append(f"[v{index}][a{index}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(segments)}:v=1:a=1[v][araw];[araw]{voice_chain()}[a]"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-i", f"public/{name}.mp4",
            "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
            # Опорный кадр каждую секунду: так Remotion быстро и надёжно достаёт любой кадр при рендере
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "30", "-keyint_min", "30",
            "-pix_fmt", "yuv420p", "-c:a", "aac",
            f"public/{name}-cut.mp4",
        ],
        check=True,
    )


# Попытки: всё более чувствительное вырезание. Проверка идёт по готовому файлу (тишина > 0,4 с при -35 дБ).
ATTEMPTS = [
    {"noise_db": -33, "min_silence": 0.30, "edge_pad": 0.07},
    {"noise_db": -30, "min_silence": 0.24, "edge_pad": 0.06},
    {"noise_db": -27, "min_silence": 0.20, "edge_pad": 0.05},
]
# Основной способ: детектор речи Silero (не зависит от шума на фоне). Параметры: (мин. пауза мс, запас мс).
VAD_PYTHON = Path(".venv/bin/python")
VAD_ATTEMPTS = [(140, 30), (100, 25), (70, 20)]
VAD_EXTRA_PAD_SEC = 0.06  # дополнительный запас вокруг речи, чтобы слова не обрывались
VAD_MAX_PAUSE_SEC = 0.3  # после нарезки пауза между речью длиннее этого недопустима
VAD_MAX_EDGE_SEC = 0.2  # и тишина в начале/конце длиннее этого тоже
WORD_LEAD_SEC = 0.18  # речь не раньше, чем за столько до первого слова куска
WORD_TAIL_SEC = 0.15  # и не позже, чем через столько после конца последнего слова (отрезает щелчок петлички)
VERIFY_NOISE_DB = -35
VERIFY_MIN_SEC = 0.4


def vad_speech(video: Path, min_silence_ms: float, pad_ms: float) -> list[list[float]]:
    out = subprocess.run(
        [str(VAD_PYTHON), "scripts/vad_segments.py", str(video), str(min_silence_ms), str(pad_ms)],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(out)


def clamp_to_words(name: str, segments: list[list[float]]) -> list[list[float]]:
    """Края кусков подрезаем по словам расшифровки: щелчок петлички и вздох VAD считает речью, а слов там нет.
    Куски, в которых нет ни одного слова, выбрасываем."""
    path = Path("public") / f"{name}.json"
    if not path.exists():
        return segments
    words = [
        (w["startMs"] / 1000, w.get("speechEndMs", w["endMs"]) / 1000)
        for w in json.loads(path.read_text(encoding="utf-8"))
    ]
    clamped = []
    for a, b in segments:
        inside = [w for w in words if w[0] < b and w[1] > a]
        if not inside:
            continue
        clamped.append([round(max(a, inside[0][0] - WORD_LEAD_SEC), 3), round(min(b, inside[-1][1] + WORD_TAIL_SEC), 3)])
    return clamped


def vad_problems(video: Path) -> list[str]:
    """Проверка готового файла детектором речи: слишком длинные паузы между речью и тишина по краям."""
    duration = duration_of(video)
    speech = vad_speech(video, 100, 20)
    if not speech:
        return ["речь не найдена"]
    problems = []
    if speech[0][0] > VAD_MAX_EDGE_SEC:
        problems.append(f"тишина в начале {speech[0][0]:.2f} с")
    for (_, prev_end), (next_start, _) in zip(speech, speech[1:]):
        if next_start - prev_end > VAD_MAX_PAUSE_SEC:
            problems.append(f"пауза {next_start - prev_end:.2f} с на {prev_end:.1f} с")
    if duration - speech[-1][1] > VAD_MAX_EDGE_SEC:
        problems.append(f"тишина в конце {duration - speech[-1][1]:.2f} с")
    return problems


def leftover_silences(video: Path) -> list[tuple[float, float]]:
    duration = duration_of(video)
    return detect_silences(video, duration, VERIFY_NOISE_DB, VERIFY_MIN_SEC)


def main() -> None:
    names = sys.argv[1:]
    # Записи других роликов в src/data/cuts.ts сохраняем: обновляются только названные в аргументах
    result: dict[str, list[list[float]]] = {}
    existing = Path("src/data/cuts.ts")
    if existing.exists():
        for key, body in re.findall(r'"([\w-]+)": (\[\[.*?\]\]),', existing.read_text(encoding="utf-8")):
            result[key] = json.loads(body)
    for name in names:
        video = Path("public") / f"{name}.mp4"
        duration = duration_of(video)
        segments = []
        if VAD_PYTHON.exists():
            for attempt, (silence_ms, pad_ms) in enumerate(VAD_ATTEMPTS, 1):
                speech = vad_speech(video, silence_ms, pad_ms)
                segments = [
                    [max(0.0, round(a - VAD_EXTRA_PAD_SEC, 3)), min(duration, round(b + VAD_EXTRA_PAD_SEC, 3))]
                    for a, b in speech
                ]
                merged = []  # соседние куски с перекрытием склеиваем
                for seg in segments:
                    if merged and seg[0] <= merged[-1][1]:
                        merged[-1][1] = max(merged[-1][1], seg[1])
                    else:
                        merged.append(seg)
                segments = clamp_to_words(name, merged)
                if len(segments) <= 1:
                    break
                render_cut_video(name, segments)
                problems = vad_problems(Path("public") / f"{name}-cut.mp4")
                if not problems:
                    print(f"  проверка речи пройдена с попытки {attempt} (пауза не длиннее {VAD_MAX_PAUSE_SEC} с, по краям не длиннее {VAD_MAX_EDGE_SEC} с)")
                    break
                print(f"  попытка {attempt}: {problems}, ужесточаю")
            else:
                print("  ВНИМАНИЕ: после всех попыток остались паузы (проверьте вручную)")
        else:
            segments = []
            for attempt, params in enumerate(ATTEMPTS, 1):
                silences = detect_silences(video, duration, params["noise_db"], params["min_silence"])
                segments = merge_short(kept_segments(duration, silences, params["edge_pad"]))
                if len(segments) <= 1:
                    break
                render_cut_video(name, segments)
                left = leftover_silences(Path("public") / f"{name}-cut.mp4")
                if not left:
                    print(f"  проверка пройдена с попытки {attempt}: тишины длиннее {VERIFY_MIN_SEC} с не осталось")
                    break
                print(f"  попытка {attempt}: осталась тишина {[(round(a, 1), round(b, 1)) for a, b in left]}, ужесточаю")
            else:
                print(f"  ВНИМАНИЕ: после всех попыток осталась тишина в готовом файле (проверьте вручную)")
        kept = sum(end - start for start, end in segments)
        print(f"{name}: {duration:.1f}s -> {kept:.1f}s (вырезано {duration - kept:.1f}s, кусков {len(segments)})")
        result[name] = segments
        if len(segments) > 1:
            print(f"  -> public/{name}-cut.mp4")

    lines = [
        "// Создаётся скриптом scripts/make_cuts.py. Куски видео (секунды), которые остаются после вырезания пауз.",
        "export const CUTS: Record<string, readonly (readonly [number, number])[]> = {",
    ]
    for name, segments in result.items():
        body = ", ".join(f"[{start}, {end}]" for start, end in segments)
        lines.append(f'  "{name}": [{body}],')
    lines.append("};")
    Path("src/data").mkdir(parents=True, exist_ok=True)
    Path("src/data/cuts.ts").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
