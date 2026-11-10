#!/usr/bin/env python3
"""Импорт кандидатов-моментов автонарезки из таблицы research/*кандидаты-v2.md в Базу (события clip.candidate). Идемпотентно.
Запуск: tools/import_clips.py [файл.md] [--src <папка источника от дома>] [--dry]  (по умолчанию — v2 от 9.11). Повторный запуск ничего не дублирует."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / "engine"))
from factory import events as E  # noqa: E402

DEFAULT = HOME / "knowledge/research/2026-11-09-автонарезка-кандидаты-v2.md"
SRC_DIR = "library/refs/youtube/loveofchristos/2026-11-01_dmqlbk4awmg"
ACTOR = "import:clips-v2"
STAMP = "2026-11-09T12:00:00+07:00" if "--src" not in sys.argv else "2026-11-10T18:30:00+07:00"  # время события фиксировано: id стабилен, повтор узнаётся


def secs(t: str) -> int:
    m, s = t.split(":")
    return int(m) * 60 + int(s)


def source() -> dict:
    global SRC_DIR
    for i, a in enumerate(sys.argv):
        if a == "--src":
            SRC_DIR = sys.argv[i + 1]
    info = json.loads((HOME / SRC_DIR / "info.info.json").read_text())
    return {"id": info["id"], "title": info["title"], "channel": info["channel"], "url": info["webpage_url"],
            "duration": info["duration"], "dir": SRC_DIR}


def rows(md: str):
    for line in md.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 8 and c[0].isdigit() and re.match(r"\d+:\d+–\d+:\d+", c[1]):
            yield c


SRC_ARG = sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else ""


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--") and a != SRC_ARG]
    path = Path(args[0]).resolve() if args else DEFAULT
    src = source()
    evs = []
    for n, span, hook, end, length, scores, total, quote in rows(path.read_text()):
        a, b = (secs(x) for x in span.split("–"))
        risk = ""
        if m := re.search(r"Риск:\s*(.+)$", quote):
            risk, quote = m.group(1).strip(), quote[:m.start()].strip().rstrip(".")
        sc = [int(x) for x in scores.split()]
        data = {"source": src, "n": int(n), "t_from": a, "t_to": b, "hook": hook.strip("«»"), "end": end.strip("«»"),
                "scores": dict(zip("ХЗУЭС", sc)), "total": float(total.strip("*").replace(",", ".")),
                "quote": quote, "has_quote": quote.lower().startswith("да"), "risk": risk}
        evs.append(E.build("clip.candidate", f"clip:{src['id'].lower()}-{int(n):02d}", data, actor=ACTOR, time=STAMP,
                           source=str(path.relative_to(HOME)), seed=f"clip:{src['id']}:{n}"))
    if "--dry" in sys.argv:
        print(f"кандидатов в таблице: {len(evs)}")
        return
    written, skipped = E.append_many(evs, skip_duplicates=True)
    print(f"записано {len(written)}, уже было {len(skipped)} (из {len(evs)})")


if __name__ == "__main__":
    main()
