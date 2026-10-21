"""Расшифровка голосовых из экспорта чата: .venv/bin/python scripts/transcribe_voices.py <папка> <выход.txt>"""
from __future__ import annotations
import subprocess, sys, tempfile
from pathlib import Path
import onnx_asr

MODEL = "gigaam-v3-e2e-ctc"
folder, out = Path(sys.argv[1]), Path(sys.argv[2])
model = onnx_asr.load_model(MODEL, providers=["CPUExecutionProvider"])
vad = onnx_asr.load_vad("silero", providers=["CPUExecutionProvider"])
rec = model.with_vad(vad)
lines = []
for f in sorted(folder.glob("*.ogg")):
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ac", "1", "-ar", "16000", str(wav)], check=True)
        text = " ".join(str(s.text if hasattr(s, "text") else s) for s in rec.recognize(str(wav)))
    lines.append(f"{f.name}: {text}")
    out.write_text("\n".join(lines), encoding="utf-8")
print("ok", len(lines))
