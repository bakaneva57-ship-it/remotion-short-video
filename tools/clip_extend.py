#!/usr/bin/env python3
"""Расширить отрезок нарезки в исходнике (договорить мысль, взять начало): новая база без пауз и новые слова GigaAM.
Использование: python3 tools/clip_extend.py <источник> <№> <от_с> <до_с>
Старые база, слова и монтажный список уходят в <№>/ext0/ (один раз, откат вручную). Дальше: edl.json → tools/clip_edl.py → сборка."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
OUT = Path.home() / "Movies" / "Ролики" / "ЧЕРНОВИКИ" / "нарезка"


def main() -> None:
    src, n, t0, t1 = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    d = HOME / "projects/dadaria-reels/media/clip-inserts" / src / f"{n:02d}"
    tag = "" if src.lower() == "dmqlbk4awmg" else src.lower() + "-"  # как в etot_build: у пастора имена без источника
    ext0 = d / "ext0"
    if not ext0.exists():
        ext0.mkdir(parents=True)
        for name in ("words.json", "edl.json", "words.edited.json"):
            if (d / name).is_file():
                shutil.copy2(d / name, ext0 / name)
        base = OUT / f"нарезка-{tag}{n:02d}-вариант-Б-без-пауз.mp4"
        if base.is_file():
            shutil.copy2(base, ext0 / base.name)
        if (d / "v1").exists():
            shutil.move(str(d / "v1"), str(ext0 / "v1"))
    shutil.rmtree(d / "v1", ignore_errors=True)  # снимок для clip_edl делается заново от новой базы
    for p in [OUT / f"нарезка-{tag}{n:02d}-вариант-Б-без-пауз.mp4", OUT / f"нарезка-{tag}{n:02d}-вариант-Б-слайд-сверху.mp4", d / "words.json", d / "words.edited.json"]:
        p.unlink(missing_ok=True)
    (d / "range.json").write_text(json.dumps({"t_from": t0, "t_to": t1}), encoding="utf-8")
    subprocess.run([sys.executable, str(HOME / "tools/etot_build.py"), src, str(n), str(t0), str(t1), "--plan-only"], check=True)
    print(f"расширено: №{n} {t0}–{t1} с")


main()
