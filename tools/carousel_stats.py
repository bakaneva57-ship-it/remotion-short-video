#!/usr/bin/env python3
"""Замеры выложенных каруселей (1-й, 3-й, 7-й день): python3 tools/carousel_stats.py [--link <папка> <ссылка>] [--now <папка>]. Служба Mac раз в час."""
import os, subprocess, sys
from pathlib import Path
HOME = Path(__file__).resolve().parents[1]
PY = HOME / "engine/remotion/.venv/bin/python"
if Path(sys.executable).resolve() != PY.resolve():
    os.execv(str(PY), [str(PY), __file__, *sys.argv[1:]])
sys.path.insert(0, str(HOME / "engine"))
from factory import carousel_stats as S  # noqa: E402
folders = sorted(p.parent for p in (HOME / "projects").glob("*/carousels/*/png"))
a = sys.argv[1:]
if a[:1] == ["--link"]:
    print(S.link(HOME / a[1], a[2]))
elif a[:1] == ["--now"]:
    print(S.measure(HOME / a[1]))
else:
    for line in S.run_due(folders):
        print(line)
