"""Метрики прохождения роликов для Студии и CLI."""
from typing import Any

from . import events as E


def rows() -> list[dict[str, Any]]:
    from datetime import datetime
    hrs = lambda a, b: round((datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 3600, 1)  # noqa: E731
    rows: dict[str, dict[str, Any]] = {}
    for e in E.find("video.created"):
        rows[e["subject"]] = {"start": e["time"], "drafts": 0, "first_draft": None, "ok": None, "fixes": 0}
    for e in E.find("video.version_rendered"):
        r = rows.setdefault(e["subject"], {"start": e["time"], "drafts": 0, "first_draft": None, "ok": None, "fixes": 0})
        if e["data"].get("kind") == "draft":
            r["drafts"] += 1
            r["first_draft"] = r["first_draft"] or e["time"]
    for e in E.find(("feedback.said", "clip.note")):
        if e["subject"] in rows:
            rows[e["subject"]]["fixes"] += 1
    for e in E.find("decision.recorded"):
        d = e["data"]
        if d.get("kind") == "mark" and e["subject"] in rows and d.get("mark") in ("best", "good", "ok") and not rows[e["subject"]]["ok"]:
            rows[e["subject"]]["ok"] = e["time"]
    out = []
    for subj, r in rows.items():
        if not r["drafts"]:
            continue
        to_ok = hrs(r["start"], r["ok"]) if r["ok"] else None
        over = [w for w, bad in (("дольше 48 ч", to_ok is not None and to_ok > 48), ("больше 2 кругов", r["drafts"] > 3)) if bad]
        out.append({"video": subj, "to_draft_h": hrs(r["start"], r["first_draft"]), "to_ok_h": to_ok, "drafts": r["drafts"],
                    "fixes": r["fixes"], "over": over})
    out.sort(key=lambda x: (x["to_ok_h"] is None, -(x["to_ok_h"] or 0)))
    return out
