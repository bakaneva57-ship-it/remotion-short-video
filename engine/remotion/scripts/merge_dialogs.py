"""Склеивает две дорожки озвучки (Fish) в одну: wav подряд, реплики второй со сдвигом, огибающие рта дописаны.

Запуск:  python3 -I scripts/merge_dialogs.py <a.wav> <a-dialog.json> <b.wav> <b-dialog.json> <out.wav> <out-dialog.json>
Диалоги в формате make_dialog_fish.py: {fps, frames, lines[{who,text,start,end}], env{герой:[уровень по кадрам]}}.
"""
import json
import struct
import sys
import wave

wa, ja, wb, jb, wout, jout = sys.argv[1:7]
a, b = json.load(open(ja, encoding="utf8")), json.load(open(jb, encoding="utf8"))
fps = a["fps"]
offset = a["frames"] / fps
def read(p):
    with wave.open(p) as w:
        return w.getframerate(), w.readframes(w.getnframes())
(sr, da), (sr2, db) = read(wa), read(wb)
assert sr == sr2, "частоты дискретизации различаются"
with wave.open(wout, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(da + db)
lines = a["lines"] + [dict(l, start=round(l["start"] + offset, 3), end=round(l["end"] + offset, 3)) for l in b["lines"]]
keys = sorted(set(a["env"]) | set(b["env"]))
env = {k: list(a["env"].get(k, [0] * a["frames"])) + list(b["env"].get(k, [0] * b["frames"])) for k in keys}
json.dump({"fps": fps, "frames": a["frames"] + b["frames"], "lines": lines, "env": env}, open(jout, "w", encoding="utf8"), ensure_ascii=False)
print("реплик", len(lines), "кадров", a["frames"] + b["frames"], "секунд", round((a["frames"] + b["frames"]) / fps))
