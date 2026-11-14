"""Сверка судей с её отметками: отметка ролика × балл Проверяющего и Критика на момент отметки (только чтение Базы).

Запуск: engine/remotion/.venv/bin/python tools/marks_table.py [--md]
Зачем: Проверяющий годен, когда её «лучшие» и «хорошие» стоят выше «не берём» (аудит 14.11, п. 4).
Число «разделение» — доля пар (понравился, отвергнут), где понравившийся набрал больше: 1,0 — судья видит её вкус, 0,5 — монетка.
Запускать после каждого изменения проверок.
"""
import collections, json, subprocess, sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "engine"))
from factory.events import iter_events  # noqa: E402

NAMES = {"best": "лучший", "good": "хороший", "ok": "нормальный", "redo": "перемонтировать", "drop": "не берём"}
ORDER = list(NAMES)


def separation(liked: list[float], dropped: list[float]) -> float | None:
    pairs = [(a, b) for a in liked for b in dropped]
    return round(sum(1 if a > b else 0.5 if a == b else 0 for a, b in pairs) / len(pairs), 2) if pairs else None


def main() -> None:
    scores = collections.defaultdict(list)
    for e, _, _ in iter_events():
        d = e.get("data", {})
        if e.get("type") == "analysis.done" and d.get("kind") == "critic":
            scores[e.get("subject")].append((e["time"], d))
    marks = json.loads(subprocess.check_output([str(HOME / "tools/factory"), "video", "marks", "--json"]))
    rows = []
    for vid, m in marks.items():
        mine = sorted(scores.get(vid, []), key=lambda r: r[0])
        before = [r for r in mine if r[0] <= m["time"]]
        d = (before or mine or [("", {})])[-1][1]
        rows.append({"mark": m["mark"], "video": vid.split("/")[-1], "date": m["time"][5:10], "version": str(d.get("version") or "—"),
                     "checker": d.get("checker"), "taste": d.get("taste"), "total": d.get("total"),
                     "note": "" if before else "оценка после отметки" if mine else "оценок нет"})
    rows.sort(key=lambda r: (ORDER.index(r["mark"]) if r["mark"] in ORDER else 9, r["video"]))
    md = "--md" in sys.argv
    sep = " | "
    if md:
        print("| Отметка | Ролик | Когда | Версия | Проверяющий | Критик | Итог | Примечание |\n|---|---|---|---|---|---|---|---|")
    for r in rows:
        cells = [NAMES.get(r["mark"], r["mark"]), r["video"], r["date"], r["version"][:40], r["checker"], r["taste"], r["total"], r["note"]]
        line = sep.join("—" if c is None else str(c) for c in cells)
        print(f"| {line} |" if md else line)
    print()
    for key, title in (("checker", "Проверяющий"), ("taste", "Критик"), ("total", "Итог")):
        by = {k: [r[key] for r in rows if r["mark"] == k and r[key] is not None] for k in ORDER}
        avg = "; ".join(f"{NAMES[k]} {sum(v) / len(v):.0f} ({len(v)})" for k, v in by.items() if v)
        print(f"{title}: среднее — {avg}; разделение понравился/отвергнут = {separation(by['best'] + by['good'], by['drop'])}")


if __name__ == "__main__":
    main()
