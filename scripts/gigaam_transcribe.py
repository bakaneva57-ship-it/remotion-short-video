"""Распознавание русской речи моделью GigaAM v3 (onnx-asr) в формат субтитров Remotion.

Запуск (из корня проекта):
    .venv/bin/python scripts/gigaam_transcribe.py public/s8343.mp4 public/s8343.json

Старый файл субтитров сохраняется в data/whisper/ (для сравнения).
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import onnx_asr

MODEL = "gigaam-v3-e2e-ctc"
LAST_TOKEN_TAIL_SEC = 0.25
SPEECH_END_PAD_SEC = 0.16
MAX_WORD_GAP_SEC = 0.4


def extract_audio(video: Path, wav: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-ac", "1", "-ar", "16000", str(wav)],
        check=True,
    )


def words_from_segment(segment) -> list[dict]:
    """Склеивает токены сегмента в слова; границы слов отмечены пробелом в начале токена."""
    words: list[dict] = []
    current: dict | None = None
    new_word = True

    for stamp, token in zip(segment.timestamps, segment.tokens):
        absolute = segment.start + stamp
        piece = token.lstrip(" ")
        starts_word = token.startswith(" ")

        if starts_word:
            new_word = True
        if not piece:
            continue

        has_sound = any(ch.isalnum() for ch in piece)
        if new_word or current is None:
            current = {"text": piece, "start": absolute, "last": absolute, "voiced": absolute}
            words.append(current)
            new_word = False
        else:
            current["text"] += piece
            current["last"] = absolute
            if has_sound:
                current["voiced"] = absolute

    return words


def load_glossary() -> dict[str, str]:
    """Словарь исправлений data/glossary.json: "ошибка": "правильно". Пользователь может дополнять."""
    path = Path("data/glossary.json")
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def fix_text(text: str, glossary: dict[str, str]) -> str:
    """Заменяет только целые слова. Ключ, оканчивающийся на "-", работает как начало слова ("ваб-")."""
    for wrong, right in glossary.items():
        end = "" if wrong.endswith("-") else r"(?!\w)"
        text = re.sub(rf"(?<!\w){re.escape(wrong)}{end}", right, text)
    return text


SENTENCE_END = re.compile(r"[.?!…][\"»]?$")


def fix_capitals(words: list[dict]) -> None:
    """Заглавная русская буква только в начале предложения: в середине делаем строчной.
    Слова, целиком написанные заглавными (аббревиатуры), и латиница не трогаются."""
    for index, word in enumerate(words):
        text = word["text"]
        starts_sentence = index == 0 or SENTENCE_END.search(words[index - 1]["text"])
        is_acronym = len(text) > 1 and text.isupper()
        if not starts_sentence and not is_acronym and re.match(r"[А-ЯЁ]", text):
            word["text"] = text[0].lower() + text[1:]


def to_captions(words: list[dict]) -> list[dict]:
    glossary = load_glossary()
    for word in words:
        word["text"] = fix_text(word["text"], glossary)
    for wrong, right in glossary.items():
        if " " not in wrong:
            continue
        parts, fixes = wrong.split(), right.split()
        if len(parts) != len(fixes):
            continue
        for i in range(len(words) - len(parts) + 1):
            window = [re.sub(r"[^\w]", "", words[i + k]["text"]).lower() for k in range(len(parts))]
            if window == [x.lower() for x in parts]:
                for k, fix in enumerate(fixes):
                    tail = re.search(r"[^\w]+$", words[i + k]["text"])
                    words[i + k]["text"] = fix + (tail.group(0) if tail else "")
    fix_capitals(words)

    captions = []
    for index, word in enumerate(words):
        start = word["start"]
        tail_end = word["last"] + LAST_TOKEN_TAIL_SEC
        next_start = words[index + 1]["start"] if index + 1 < len(words) else None
        if next_start is not None and next_start - tail_end < MAX_WORD_GAP_SEC:
            end = max(next_start, start + 0.05)
        else:
            end = tail_end

        start_ms = round(start * 1000)
        end_ms = round(end * 1000)
        captions.append(
            {
                "text": word["text"] if index == 0 else " " + word["text"],
                "startMs": start_ms,
                "endMs": end_ms,
                "timestampMs": (start_ms + end_ms) // 2,
                "confidence": 1.0,
                # Настоящий конец речи слова (последний звучащий токен + запас): по нему режутся паузы
                "speechEndMs": round((word["voiced"] + SPEECH_END_PAD_SEC) * 1000),
            }
        )
    return captions


def main() -> None:
    video = Path(sys.argv[1])
    out = Path(sys.argv[2])

    model = onnx_asr.load_model(MODEL, providers=["CPUExecutionProvider"])
    vad = onnx_asr.load_vad("silero", providers=["CPUExecutionProvider"])
    recognizer = model.with_vad(vad).with_timestamps()

    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        extract_audio(video, wav)
        words: list[dict] = []
        for segment in recognizer.recognize(str(wav)):
            words.extend(words_from_segment(segment))

    captions = to_captions(words)

    if out.exists():
        backup = Path("data/whisper") / out.name
        backup.parent.mkdir(parents=True, exist_ok=True)
        if not backup.exists():
            shutil.copy(out, backup)

    out.write_text(json.dumps(captions, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{out}: {len(captions)} слов")


if __name__ == "__main__":
    main()
