"""Проверка стыков вставок: подпись не пересекает границу вставки ни на кадр (python3 tools/clip_caption_check.py [источник])."""
import glob
import json
import sys

FR = 1 / 30
bad = 0
for p in sorted(glob.glob("projects/dadaria-reels/media/clip-inserts/*/*/plan.json")):
    pl = json.load(open(p))
    for x in pl.get("inserts", []):
        for edge in (x["from"], x["to"]):
            for c in pl["captions"]:
                if c["from"] + FR / 2 < edge < c["to"] - FR / 2:
                    bad += 1
                    print(f"{p}: подпись «{c.get('big') or c.get('small')}» {c['from']}–{c['to']} пересекает стык {edge}")
print("нарушений:", bad)
sys.exit(1 if bad else 0)
