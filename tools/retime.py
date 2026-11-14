#!/usr/bin/env python3
"""Переносит слова и вставки ролика на новую шкалу после дорезки пауз (куски из scripts/tighten_pauses.py), не теряя ручных правок подписей.
Использование: python3 tools/retime.py <папка ролика clip-inserts/<имя>/01> <куски.json>  — правит words.json и montage.json (копии *.before-retime.json)."""
import json
import shutil
import sys
from pathlib import Path


def mapper(segs: list[list[float]]):
    starts, pos = [], 0.0
    for a, b in segs:
        starts.append(pos)
        pos += b - a

    def m(t: float) -> float:
        for (a, b), s in zip(segs, starts):
            if t < a:
                return s  # попало в вырезанную паузу — к началу следующего куска
            if t <= b:
                return s + t - a
        return pos
    return m


def main(d: Path, segs_f: Path) -> None:
    m = mapper(json.loads(segs_f.read_text(encoding="utf-8")))
    for name in ("words.json", "montage.json"):
        shutil.copy(d / name, d / name.replace(".json", ".before-retime.json"))
    wf = d / "words.json"
    words = json.loads(wf.read_text(encoding="utf-8"))
    for w in words:
        a, b = m(w["startMs"] / 1000), m(w["endMs"] / 1000)
        for k in ("timestampMs", "speechEndMs"):
            if k in w:
                w[k] = round(min(b, max(a, m(w[k] / 1000))) * 1000)
        w["startMs"], w["endMs"] = round(a * 1000), round(b * 1000)
    words = [w for w in words if w["endMs"] - w["startMs"] >= 30]  # слово целиком ушло в вырезанный стык — подписи у него нет
    wf.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    mf = d / "montage.json"
    mon = json.loads(mf.read_text(encoding="utf-8"))
    for k in mon.get("stickers") or []:
        if "from" in k:
            k["from"] = round(m(k["from"]), 2)
    for ov in (mon.get("inserts") or {}).values():
        if "from" in ov:
            ov["from"] = round(m(ov["from"]), 2)
    for z in mon.get("zooms") or []:
        for key in ("from", "to"):
            if key in z:
                z[key] = round(m(z[key]), 2)
    if mon.get("title_to"):
        mon["title_to"] = round(m(mon["title_to"]), 2)
    mf.write_text(json.dumps(mon, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"перенесено: слов {len(words)}, наклеек {len(mon.get('stickers') or [])}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
