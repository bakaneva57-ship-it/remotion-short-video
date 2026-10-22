"""Привязывает субтитры к реальной речи озвучки: слова из ASR (GigaAM) дают тайминги, текст берётся из сценария (display).
Исправляет start/end реплик в mult-dialog JSON и пересчитывает огибающую рта. Запуск:
python3 scripts/align_captions.py <asr.json> <dialog.json> <dialog.wav> <captions-out.json>"""
from __future__ import annotations
import json, math, struct, sys, wave
from pathlib import Path

asr = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
dpath = Path(sys.argv[2])
dialog = json.loads(dpath.read_text(encoding="utf-8"))
FPS = dialog["fps"]
words = [(w["startMs"] / 1000, w.get("speechEndMs", w["endMs"]) / 1000) for w in asr]
caps: list[dict] = []
for line in dialog["lines"]:
    lo, hi = line["start"] - 0.15, line["end"] + 0.15
    inside = [w for w in words if lo <= w[0] < hi]
    if not inside:
        continue
    disp = line["text"].split()
    n, m = len(inside), len(disp)
    starts = []
    for j in range(m):
        k = j if n == m else round(j * (n - 1) / max(1, m - 1))
        starts.append(inside[k][0])
    line["start"] = round(inside[0][0] - 0.05, 3)
    line["end"] = round(inside[-1][1] + 0.12, 3)
    for j, text in enumerate(disp):
        s = starts[j]
        e = starts[j + 1] if j + 1 < m else line["end"]
        caps.append({"text": text, "startMs": int(s * 1000), "endMs": int(max(e, s + 0.15) * 1000), "timestampMs": int((s + e) / 2 * 1000), "confidence": 1})
with wave.open(sys.argv[3]) as w:
    sr, nfr = w.getframerate(), w.getnframes()
    data = struct.unpack(f"<{nfr}h", w.readframes(nfr))
env = {"hero": [], "claude": []}
for f in range(dialog["frames"]):
    seg = data[int(f / FPS * sr): int((f + 1) / FPS * sr)] or (0,)
    rms = math.sqrt(sum(x * x for x in seg) / len(seg)) / 32768
    who = next((l["who"] for l in dialog["lines"] if l["start"] - 0.05 <= f / FPS < l["end"] + 0.05), None)
    for k in env:
        env[k].append(round(min(1.0, rms * 6), 3) if k == who else 0)
dialog["env"] = env
dpath.write_text(json.dumps(dialog, ensure_ascii=False), encoding="utf-8")
Path(sys.argv[4]).write_text(json.dumps(caps, ensure_ascii=False), encoding="utf-8")
print(len(caps), "слов;", [(l["start"], l["end"]) for l in dialog["lines"]][:4])
