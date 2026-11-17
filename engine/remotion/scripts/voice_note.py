"""Голосовая заметка из Студии → текст (GigaAM на CPU, локально). Запуск: .venv/bin/python scripts/voice_note.py <аудио>"""
import subprocess, sys, tempfile
import onnx_asr

src = sys.argv[1]
with tempfile.TemporaryDirectory() as d:
    wav = f"{d}/a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", wav], check=True)
    m = onnx_asr.load_model("gigaam-v3-e2e-ctc", providers=["CPUExecutionProvider"])
    # длинные заметки режем на куски по 25 с: модель рассчитана на короткие фразы
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "segment", "-segment_time", "25", "-c", "copy", f"{d}/p%03d.wav"], check=True)
    import glob
    print(" ".join(m.recognize(p).strip() for p in sorted(glob.glob(f"{d}/p*.wav"))).strip())
