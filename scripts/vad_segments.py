"""Находит речь в видео детектором Silero VAD (устойчив к шуму улицы, в отличие от порога громкости).

Запуск: .venv/bin/python scripts/vad_segments.py <видео> [min_silence_ms] [pad_ms]
Печатает JSON: [[начало, конец], ...] в секундах (куски, где есть речь).
"""

import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
import onnx_asr


def load_audio(video: str) -> np.ndarray:
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "16000", str(wav)], check=True)
        with wave.open(str(wav), "rb") as fh:
            raw = fh.readframes(fh.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def speech_segments(video: str, min_silence_ms: float = 200, pad_ms: float = 60) -> list[list[float]]:
    waveform = load_audio(video)
    vad = onnx_asr.load_vad("silero", providers=["CPUExecutionProvider"])
    batches = vad.segment_batch(
        waveform[None, :],
        np.array([len(waveform)], dtype=np.int64),
        16_000,
        threshold=0.5,
        min_silence_duration_ms=min_silence_ms,
        speech_pad_ms=pad_ms,
        min_speech_duration_ms=150,
        max_speech_duration_s=3600,
    )
    segments = next(iter(batches))
    return [[round(s / 16000, 3), round(e / 16000, 3)] for s, e in segments]


if __name__ == "__main__":
    video = sys.argv[1]
    ms = float(sys.argv[2]) if len(sys.argv) > 2 else 200
    pad = float(sys.argv[3]) if len(sys.argv) > 3 else 60
    print(json.dumps(speech_segments(video, ms, pad)))
