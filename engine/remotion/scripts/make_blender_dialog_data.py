"""Данные для ролика «Blender-диалог» (Mult-blender-dialog).
Берёт timing.json из Blender-проекта (реплики, тайминги озвучки), прогоняет озвучку через GigaAM,
выравнивает субтитры (align_captions.py) и считает моменты склеек камер.
Запуск: .venv/bin/python scripts/make_blender_dialog_data.py <timing.json> <cuts-доли.json|-> [папка в public/mult]"""
from __future__ import annotations
import json, subprocess, sys
from pathlib import Path

FPS = 30
timing = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out = Path("public/mult") / (sys.argv[3] if len(sys.argv) > 3 else "blender-dialog")
out.mkdir(parents=True, exist_ok=True)
wav = out / "dialog.wav"
src_wav = Path(sys.argv[1]).parent / "аудио" / "dialogue_audio.wav"
if src_wav.exists():
    import shutil
    shutil.copy(src_wav, wav)
frames = round(timing["total"] * FPS)
# доля реплики, на которой камера перескакивает на слушающего (как в create_dialogue.py: DIALOGUE[..].cut)
cut_fracs = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 and sys.argv[2] != "-" else {}

dialog = {"fps": FPS, "frames": frames, "env": {},
          "lines": [{"who": l["who"], "text": l["text"], "start": l["t0"], "end": round(l["t0"] + l["dur"], 3)} for l in timing["lines"]]}
dpath = out / "dialog.json"
dpath.write_text(json.dumps(dialog, ensure_ascii=False), encoding="utf-8")
asr = out / "asr.json"
subprocess.run([".venv/bin/python", "scripts/gigaam_transcribe.py", str(wav), str(asr)], check=True)
subprocess.run(["python3", "scripts/align_captions.py", str(asr), str(dpath), str(wav), str(out / "captions.json")], check=True)

# Если GigaAM услышал другое число слов (английские слова, «Yes Production»), align_captions сопоставляет
# слова по номерам и ошибается: раскладываем слова реплики по слогам внутри её границ.
import re
dialog = json.loads(dpath.read_text(encoding="utf-8"))
caps = json.loads((out / "captions.json").read_text(encoding="utf-8"))
asr_words = json.loads(asr.read_text(encoding="utf-8"))
fixed, fixed_lines = [], []
# каждое слово относим к ближайшей по времени реплике (без дублей на стыках)
owner = [min(range(len(dialog["lines"])), key=lambda i: max(0, dialog["lines"][i]["start"] * 1000 - c["startMs"], c["startMs"] - dialog["lines"][i]["end"] * 1000)) for c in caps]
for i, line in enumerate(dialog["lines"]):
    lo, hi = line["start"] * 1000, line["end"] * 1000
    mine = [c for c, o in zip(caps, owner) if o == i]
    n_asr = sum(1 for w in asr_words if lo - 150 <= w["startMs"] < hi - 50)
    if n_asr == len(mine):
        fixed += mine
        continue
    weights = [max(1, len(re.findall(r"[аеёиоуыэюяaeiouy]+", c["text"].lower()))) for c in mine]
    total, t, gap = sum(weights), lo, 60
    span = hi - lo - gap * (len(mine) - 1)
    for c, wgt in zip(mine, weights):
        d = span * wgt / total
        fixed.append({**c, "startMs": int(t), "endMs": int(t + d), "timestampMs": int(t + d / 2)})
        t += d + gap
    fixed_lines.append(line["text"])
(out / "captions.json").write_text(json.dumps(fixed, ensure_ascii=False), encoding="utf-8")
print("перераскладка по слогам:", fixed_lines)

cuts = []
for i, l in enumerate(timing["lines"]):
    cuts.append(round((l["t0"] - 0.05) * FPS))
    if str(i) in cut_fracs:
        cuts.append(round((l["t0"] + l["dur"] * cut_fracs[str(i)]) * FPS))
(out / "cuts.json").write_text(json.dumps({"frames": frames, "cuts": sorted(set(max(1, c) for c in cuts))}), encoding="utf-8")
print("кадров:", frames, "склейки:", sorted(set(cuts)))
