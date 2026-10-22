"""Тестовая озвучка диалога голосом macOS (Милена) -> public/mult/dialog.wav + mult-dialog.json (реплики и огибающая громкости по кадрам).
Запуск: python3 scripts/make_dialog.py"""
from __future__ import annotations
import json, subprocess, tempfile, wave, struct, math
from pathlib import Path

FPS = 30
GAP = 0.35
LINES = [
    ("man", "Клод, я удалил базу!"),
    ("cube", "Спокойно. Есть папка бэкап."),
    ("man", "Я сделал копию. Во вторник."),
    ("cube", "Сегодня пятница."),
]
out = Path("public/mult"); out.mkdir(parents=True, exist_ok=True)
tmp = Path(tempfile.mkdtemp())
parts = []
for i, (who, text) in enumerate(LINES):
    aiff = tmp / f"{i}.aiff"; wav = tmp / f"{i}.wav"
    subprocess.run(["say", "-v", "Milena", "-r", "190", "-o", str(aiff), text], check=True)
    af = "aresample=44100" if who == "man" else "asetrate=44100*0.78,aresample=44100,atempo=1.282"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(aiff), "-af", af, "-ac", "1", "-ar", "44100", str(wav)], check=True)
    parts.append((who, text, wav))

def read(p):
    with wave.open(str(p)) as w:
        n = w.getnframes(); data = struct.unpack(f"<{n}h", w.readframes(n)); return list(data)

sr = 44100
total: list[int] = [0] * int(0.3 * sr)
lines = []
for who, text, wav in parts:
    d = read(wav)
    start = len(total) / sr
    total += d
    lines.append({"who": who, "text": text, "start": round(start, 3), "end": round(len(total) / sr, 3)})
    total += [0] * int(GAP * sr)
total += [0] * int(0.4 * sr)
with wave.open(str(out / "dialog.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(struct.pack(f"<{len(total)}h", *total))
frames = math.ceil(len(total) / sr * FPS)
env = {"man": [], "cube": []}
for f in range(frames):
    a, b = int(f / FPS * sr), int((f + 1) / FPS * sr)
    seg = total[a:b] or [0]
    rms = math.sqrt(sum(x * x for x in seg) / len(seg)) / 32768
    t = f / FPS
    who = next((l["who"] for l in lines if l["start"] <= t < l["end"]), None)
    for k in env: env[k].append(round(min(1.0, rms * 6), 3) if k == who else 0)
Path("src/data/mult-dialog.json").write_text(json.dumps({"fps": FPS, "frames": frames, "lines": lines, "env": env}, ensure_ascii=False), encoding="utf-8")
print(lines, frames)
