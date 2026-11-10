#!/usr/bin/env python3
"""Расшифровка 16 нарезок подкаста моделью Whisper large-v3 (faster-whisper) для сверки с GigaAM.
Пишет library/refs/youtube/dash-and-girls/<источник>/whisper/NN.json (слова с таймкодами от начала всего видео)."""
import json, subprocess, sys, tempfile, pathlib
from faster_whisper import WhisperModel
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "library/refs/youtube/dash-and-girls/2026-11-10_p5ze89avv8w"
batch = json.load(open(ROOT / "knowledge/clips/batch-P5ZE89AvV8w.json"))
only = {int(x) for x in sys.argv[1:]}
model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
for c in batch:
    n = c["n"]
    if only and n not in only: continue
    out = SRC / "whisper" / f"{n:02d}.json"
    if out.exists(): continue
    t0, t1 = c["t_from"] - 1, c["t_to"] + 1
    with tempfile.TemporaryDirectory() as td:
        wav = f"{td}/a.wav"
        subprocess.run(["ffmpeg","-y","-v","error","-ss",str(t0),"-to",str(t1),"-i",str(SRC/"video.mp4"),"-vn","-ac","1","-ar","16000",wav],check=True)
        segs, _ = model.transcribe(wav, language="ru", word_timestamps=True, vad_filter=False, beam_size=5)
        words = [{"w": w.word.strip(), "s": round(w.start+t0,2), "e": round(w.end+t0,2)} for s in segs for w in s.words]
    out.write_text(json.dumps({"n": n, "words": words}, ensure_ascii=False))
    print(n, len(words), flush=True)
