"""Измерить треки library/music (длительность, темп, громкость LUFS, «энергия» 0–1) и дописать в tags.json (запуск: engine/remotion/.venv/bin/python tools/music_analyze.py)."""
import json
import re
import subprocess
from pathlib import Path

import essentia.standard as es

LIB = Path(__file__).resolve().parents[1] / "library/music"
tf = LIB / "tags.json"
tags = json.loads(tf.read_text())
for f in sorted(LIB.glob("*/*.mp3")):
    k = f.stem
    t = tags.setdefault(k, {"tag": f.parent.name, "title": "", "author": "Mixkit", "source": "mixkit.co (скачано 10.11 до каталога)", "license": "Mixkit Free License", "date": "2026-11-10"})
    if "bpm" in t and t.get("path") == str(f.relative_to(LIB)):
        continue
    a = es.MonoLoader(filename=str(f), sampleRate=22050)()
    bpm = es.RhythmExtractor2013(method="degara")(a)[0]
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    onset = float(es.OnsetRate()(a)[1])
    energy = round(min(1.0, (lufs + 30) / 20 * 0.5 + min(bpm, 160) / 160 * 0.3 + min(onset, 4) / 4 * 0.2), 2)
    t.update(path=str(f.relative_to(LIB)), dur=round(len(a) / 22050, 1), bpm=round(bpm), lufs=lufs, energy=energy)
    print(k, t["tag"], t["dur"], t["bpm"], lufs, energy)
tf.write_text(json.dumps(tags, ensure_ascii=False, indent=1))
