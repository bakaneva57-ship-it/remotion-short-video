"""
Готовит озвучку для create_dialogue.py:
  аудио/*.wav|mp3  ->  обрезка тишины, ускорение под лимит времени, склейка,
  огибающая громкости по кадрам (для липсинка)  ->  аудио/dialogue_audio.wav + timing.json

Чтобы заменить голоса (например на Fish Audio), положите свои файлы в папку аудио/
под теми же именами (1_man, 2_woman, ...) и запустите:  python3 prepare_audio.py
"""
import json
import os
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "аудио")
FPS = 30
LIMIT = 10.0          # длина ролика, с
GAP = 0.3             # пауза между репликами, с
LEAD = 0.10           # тишина в начале, с
SR = 44100

# (файл без расширения, кто говорит, текст на экране, ускорение голоса)
# реплики: из script.json (name, who, text для субтитров); скорость голоса 1.0
SPEED = 1.12          # S2-Pro с акцентами говорит медленнее S1; слегка ускоряем (высота голоса не меняется)
LINES = [(l["name"], l["who"], l["text"], SPEED) for l in json.load(open(os.path.join(HERE, "script.json"), encoding="utf-8"))["lines"]]
MAX_PAUSE = 0.24      # самая длинная пауза внутри реплики, с
TAIL = 1.6            # после последней реплики: ещё держат объятие


def run(*cmd):
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)


def find(name):
    for ext in (".wav", ".mp3", ".m4a"):
        p = os.path.join(AUDIO, name + ext)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def read_wav(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def envelope(x):
    """Громкость (0..1) и «форма гласной» (0 — «о/у», 1 — «и/е») на каждый кадр."""
    hop = SR // FPS
    n = len(x) // hop + 1
    rms, cen = [], []
    freqs = np.fft.rfftfreq(hop * 2, 1 / SR)
    band = (freqs > 200) & (freqs < 4500)
    for i in range(n):
        w = x[i * hop:(i + 2) * hop]
        w = np.pad(w, (0, hop * 2 - len(w)))
        rms.append(np.sqrt(np.mean(w[:hop] ** 2) + 1e-12))
        mag = np.abs(np.fft.rfft(w * np.hanning(len(w))))[band]
        cen.append(float((mag * freqs[band]).sum() / (mag.sum() + 1e-9)))
    rms = np.array(rms)
    rms = rms / (np.percentile(rms, 92) + 1e-9)
    sm = np.convolve(rms, [0.25, 0.5, 0.25], mode="same")
    sm[sm < 0.12] = 0
    amp = np.clip(sm * 1.1, 0, 1)
    cen = np.array(cen)
    voiced = amp > 0.2
    lo, hi = (np.percentile(cen[voiced], [20, 80]) if voiced.sum() > 4 else (800, 2500))
    shape = np.clip((cen - lo) / max(hi - lo, 1), 0, 1)
    shape = np.convolve(shape, [0.25, 0.5, 0.25], mode="same")
    return ([round(float(v), 3) for v in amp], [round(float(v), 3) for v in shape])


os.makedirs(os.path.join(AUDIO, "trim"), exist_ok=True)
parts, timing, t = [], [], LEAD
for name, who, text, speed in LINES:
    out = os.path.join(AUDIO, "trim", name + ".wav")
    run("ffmpeg", "-y", "-i", find(name), "-af",
        "silenceremove=start_periods=1:start_threshold=-55dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-55dB,areverse,"
        # паузы внутри реплики сжимаем до MAX_PAUSE (разметка [break] у Fish даёт слишком долгие)
        f"silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-42dB:stop_silence={MAX_PAUSE},"
        f"atempo={speed}", "-ar", str(SR), "-ac", "1", out)
    x = read_wav(out)
    dur = len(x) / SR
    amp, shape = envelope(x)
    timing.append(dict(who=who, text=text, t0=round(t, 3), dur=round(dur, 3), env=amp, shape=shape))
    parts.append((t, x))
    t += dur + GAP

total = round(t - GAP + TAIL, 2)
mix = np.zeros(int(total * SR) + SR)
for t0, x in parts:
    i = int(t0 * SR)
    end = min(i + len(x), len(mix))
    mix[i:end] += x[:end - i]
mix = mix[:int(total * SR)]
mix = mix / max(1.0, np.abs(mix).max() / 0.9)
out = os.path.join(AUDIO, "dialogue_audio.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())

with open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8") as f:
    json.dump(dict(total=total, speech_end=round(t - GAP, 3), lines=timing), f, ensure_ascii=False)
print(f"реплик: {len(timing)}, речь до {t - GAP:.2f} c, ролик {total:.1f} c -> {out}")
