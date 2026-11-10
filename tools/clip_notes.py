"""Невыполненные правки к нарезкам: все clip.note новее последнего «готово» по этой нарезке (python3 tools/clip_notes.py [источник])."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from factory import events as E, work as W  # noqa: E402


def pending(source: str = "") -> dict[str, list[dict]]:
    done: dict[str, str] = {}  # клип -> время последнего «готово»
    for r in W.requests():
        subj = r["event"]["subject"].removesuffix("-note").removesuffix("-all")
        for u in r["updates"]:
            if u["data"]["stage"] == "done":
                done[subj] = max(done.get(subj, ""), u["time"])
    out: dict[str, list[dict]] = {}
    for n in E.find("clip.note"):
        if source and source.lower() not in n["subject"]:
            continue
        if n["time"] > done.get(n["subject"], ""):
            out.setdefault(n["subject"], []).append(n)
    return out


if __name__ == "__main__":
    res = pending(sys.argv[1] if len(sys.argv) > 1 else "")
    for clip, notes in sorted(res.items()):
        print(f"\n## {clip}")
        for n in notes:
            print(f"- [{n['time'][5:16]}] {n['data']['text']}")
    print(f"\nНевыполненных правок: {sum(map(len, res.values()))} в {len(res)} нарезках")
