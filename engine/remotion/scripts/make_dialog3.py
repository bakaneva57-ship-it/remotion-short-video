"""Озвучка диалога бесплатными нейроголосами Edge TTS (неофициальный API Microsoft; для теста) -> public/mult/dialog3.wav
и src/data/mult-dialog3.json (реплики, огибающая громкости по кадрам). Запуск: .venv/bin/python scripts/make_dialog_edge.py"""
from __future__ import annotations
import asyncio, json, math, struct, subprocess, tempfile, wave
from pathlib import Path
import edge_tts

FPS, GAP, SR = 30, 0.3, 44100
LINES = [
    ("hero", "Клод, у меня память закончилась!", "ru-RU-DmitryNeural", "+30Hz", "+14%"),
    ("claude", "Нашёл старые рендеры. Удалил. Четырнадцать гигов.", "ru-RU-DmitryNeural", "-32Hz", "-4%"),
    ("hero", "А место чё не прибавилось?", "ru-RU-DmitryNeural", "+30Hz", "+10%"),
    ("claude", "Всё в корзине.", "ru-RU-DmitryNeural", "-32Hz", "-10%"),
    ("hero", "В какой корзине?!", "ru-RU-DmitryNeural", "+34Hz", "+14%"),
]


async def synth(text, voice, pitch, rate, path):
    await edge_tts.Communicate(text, voice, pitch=pitch, rate=rate).save(str(path))


def read(p):
    with wave.open(str(p)) as w:
        n = w.getnframes()
        return list(struct.unpack(f"<{n}h", w.readframes(n)))


tmp = Path(tempfile.mkdtemp())
total: list[int] = [0] * int(0.3 * SR)
lines = []
for i, (who, text, voice, pitch, rate) in enumerate(LINES):
    mp3, wav = tmp / f"{i}.mp3", tmp / f"{i}.wav"
    asyncio.run(synth(text, voice, pitch, rate, mp3))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ac", "1", "-ar", str(SR), str(wav)], check=True)
    d = read(wav)
    start = len(total) / SR
    total += d
    lines.append({"who": who, "text": text, "start": round(start, 3), "end": round(len(total) / SR, 3)})
    total += [0] * int(GAP * SR)
total += [0] * int(1.0 * SR)
out = Path("public/mult")
with wave.open(str(out / "dialog3.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(struct.pack(f"<{len(total)}h", *total))
frames = math.ceil(len(total) / SR * FPS)
env = {"hero": [], "claude": []}
for f in range(frames):
    seg = total[int(f / FPS * SR): int((f + 1) / FPS * SR)] or [0]
    rms = math.sqrt(sum(x * x for x in seg) / len(seg)) / 32768
    t = f / FPS
    who = next((l["who"] for l in lines if l["start"] <= t < l["end"]), None)
    for k in env:
        env[k].append(round(min(1.0, rms * 6), 3) if k == who else 0)
Path("src/data/mult-dialog3.json").write_text(json.dumps({"fps": FPS, "frames": frames, "lines": lines, "env": env}, ensure_ascii=False), encoding="utf-8")
print(lines, frames)
