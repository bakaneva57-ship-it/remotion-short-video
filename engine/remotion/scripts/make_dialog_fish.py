"""Озвучка диалога голосами Fish Audio -> public/mult/dialog3.wav и src/data/mult-dialog3.json.
Ключ читается из .env (FISH_AUDIO_API_KEY), голоса из data/voices.json, реплики из data/mult-script-disk.json.
Запуск: [VOICES=data/voices-lyova.json] python3 scripts/make_dialog_fish.py [сценарий.json] [выход.wav] [выход.json]
Переменная VOICES меняет файл голосов; в огибающей рта будут все говорящие из реплик.
В реплике может быть поле display (текст субтитров с цензурой), озвучивается text."""
from __future__ import annotations
import json, math, struct, subprocess, sys, tempfile, urllib.error, urllib.request, wave
from pathlib import Path

FPS, GAP, SR = 30, 0.3, 44100
key = next(l.split("=", 1)[1].strip() for l in Path(".env").read_text(encoding="utf-8").splitlines() if l.startswith("FISH_AUDIO_API_KEY="))
import os
voices = json.loads(Path(os.environ.get("VOICES", "data/voices.json")).read_text(encoding="utf-8"))
script = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else "data/mult-script-disk.json").read_text(encoding="utf-8"))
OUT_WAV = sys.argv[2] if len(sys.argv) > 2 else "public/mult/dialog3.wav"
OUT_JSON = sys.argv[3] if len(sys.argv) > 3 else "src/data/mult-dialog3.json"


def tts(text: str, voice: str, path: Path) -> None:
    body = json.dumps({"text": text, "reference_id": voice, "format": "mp3"}).encode()
    req = urllib.request.Request("https://api.fish.audio/v1/tts", data=body, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "model": voices.get("model", "s2-pro")})
    try:
        with urllib.request.urlopen(req, timeout=120) as f:
            path.write_bytes(f.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"Fish Audio: {e.code} {e.read().decode()[:200]}")


def read(p: Path) -> list[int]:
    with wave.open(str(p)) as w:
        n = w.getnframes()
        return list(struct.unpack(f"<{n}h", w.readframes(n)))


tmp = Path(tempfile.mkdtemp())
total: list[int] = [0] * int(0.3 * SR)
lines = []
for i, line in enumerate(script):
    mp3, wav = tmp / f"{i}.mp3", tmp / f"{i}.wav"
    tts(line["text"], voices[line["who"]], mp3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ac", "1", "-ar", str(SR), str(wav)], check=True)
    d = read(wav)
    start = len(total) / SR
    total += d
    lines.append({"who": line["who"], "text": line.get("display", line["text"]), "start": round(start, 3), "end": round(len(total) / SR, 3)})
    total += [0] * int(GAP * SR)
total += [0] * int(1.0 * SR)
with wave.open(OUT_WAV, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(struct.pack(f"<{len(total)}h", *total))
frames = math.ceil(len(total) / SR * FPS)
env = {k: [] for k in dict.fromkeys(l["who"] for l in lines)}
for f in range(frames):
    seg = total[int(f / FPS * SR): int((f + 1) / FPS * SR)] or [0]
    rms = math.sqrt(sum(x * x for x in seg) / len(seg)) / 32768
    who = next((l["who"] for l in lines if l["start"] <= f / FPS < l["end"]), None)
    for k in env:
        env[k].append(round(min(1.0, rms * 6), 3) if k == who else 0)
Path(OUT_JSON).write_text(json.dumps({"fps": FPS, "frames": frames, "lines": lines, "env": env}, ensure_ascii=False), encoding="utf-8")
print(lines, frames)
