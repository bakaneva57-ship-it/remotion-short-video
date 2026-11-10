#!/usr/bin/env python3
"""Хук-перестановка и чистка нарезки одной командой: куски слов (хук первым) + авто-вырезание паразитов → edl.json → clip_edl.py.
Использование: python3 tools/clip_edl_make.py <источник> <№> '<json>'   json: {"segments": [[от,до],…], "drop": [idx…], "text": {"idx": "слово"}}
Паразиты (э-э, а-а, эм, ну, типа, короче) вырезаются сами; в text можно править регистр и написание («Бог», «с7ксуальная»).
После: python3 tools/clip_batch.py <источник> --only <№> (рендер, заголовок и конец из thesis-<источник>.json)."""
import json
import re
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
FILLER = re.compile(r"^(э[-э]*|а-а[-а]*|а-э|эм+|мм+|м-м|бэ|мэ|ну|типа|короче)[,.!?…]*$", re.I)


def main() -> None:
    src, n, spec = sys.argv[1], int(sys.argv[2]), json.loads(sys.argv[3])
    d = HOME / "projects/dadaria-reels/media/clip-inserts" / src / f"{n:02d}"
    v1 = d / "v1" / "words.json"
    words = json.loads((v1 if v1.is_file() else d / "words.json").read_text(encoding="utf-8"))  # индексы всегда от оригинала
    auto = {i for i, w in enumerate(words) if FILLER.match(w["text"].strip())}
    drop = sorted(auto | set(spec.get("drop", [])))
    segs = [{"from": a, "to": b, "drop": [i for i in drop if a <= i <= b]} for a, b in spec["segments"]]
    edl = {"segments": segs, "max_gap": 0.7, "text": {str(k): v for k, v in spec.get("text", {}).items()}}
    (d / "edl.json").write_text(json.dumps(edl, ensure_ascii=False), encoding="utf-8")
    print(f"№{n}: вырезано паразитов {len(auto)}, всего слов убрано {len(drop)}")
    subprocess.run([sys.executable, str(HOME / "tools/clip_edl.py"), src, str(n)], check=True)


main()
