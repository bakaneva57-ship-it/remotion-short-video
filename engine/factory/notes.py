"""Лента правок (notes-ribbon-v0.1): у каждой правки статус — ждёт / в работе / сделана / отклонена; заказ закрывается сам, когда погашены все его правки.

Правка — событие clip.note (Нарезка) или feedback.said (ролик). Погашение — note.resolved {note, status, what, version?};
последнее погашение действует (исправление = новое событие поверх). Пересборка правку не гасит: гасит Claude после проверки.
"""
from __future__ import annotations

import os

from typing import Any

from . import events as E
from . import work as W

NOTE_TYPES = ("clip.note", "feedback.said")


def _resolutions() -> dict[str, dict[str, Any]]:
    """id правки → последнее её погашение."""
    return {ev["data"]["note"]: ev for ev in E.find("note.resolved")}


def _order_subject(subject: str) -> str:
    return subject.removesuffix("-note").removesuffix("-all")


def who(actor: str) -> str:
    """Имя исполнителя для Студии (18.11 её просьба: видно, кто сейчас работает над правкой)."""
    return "Codex" if "codex" in actor else "Claude" if actor == "claude" else "скрипт" if actor.startswith("script:") else actor


def actor() -> str:
    """Кто пишет событие: FACTORY_ACTOR=codex у Codex, по умолчанию claude (схема Базы: codex → script:codex)."""
    a = os.environ.get("FACTORY_ACTOR", "claude").strip().lower()
    return "claude" if a in ("", "claude") else f"script:{a}"


def _taken(subject: str) -> str | None:
    """Исполнитель незакрытого взятого заказа по этой нарезке/ролику (этап после «requested») или None."""
    for r in W.requests():
        if _order_subject(r["event"]["subject"]) != subject or not r["updates"]:
            continue
        if r["updates"][-1]["data"]["stage"] not in ("done", "failed"):
            return who(r["updates"][-1]["actor"])
    return None


def state(note: dict[str, Any], res: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """Статус одной правки для Студии: status = waiting | working | applied | rejected."""
    res = _resolutions() if res is None else res
    r = res.get(note["id"])
    if r:
        d = r["data"]
        return {"status": d["status"], "what": d["what"], "version": d.get("version"), "resolved": r["time"], "who": who(r["actor"])}
    t = _taken(note["subject"])
    return {"status": "working" if t else "waiting", "what": "", "version": None, "resolved": None, "who": t}


def pending(source: str = "") -> list[dict[str, Any]]:
    """Непогашенные правки (старые первыми); source — кусок subject, например p5ze89avv8w."""
    res = _resolutions()
    return [n for n in E.find(NOTE_TYPES) if n["id"] not in res and n.get("actor") == "user"
            and (not source or source.lower() in n["subject"])]


def _close_orders(subject: str, what: str) -> list[str]:
    """Закрыть незакрытые заказы по subject, если у него не осталось непогашенных правок. Возвращает id закрытых."""
    left = [n for n in pending() if n["subject"] == subject]
    if left:
        return []
    closed = []
    for r in W.requests():
        if _order_subject(r["event"]["subject"]) != subject:
            continue
        if not r["updates"] or r["updates"][-1]["data"]["stage"] not in ("done", "failed"):
            W.update(r["event"]["id"], "done", note=what, force=True)
            closed.append(r["event"]["id"])
    return closed


def resolve(note_id: str, status: str, what: str, version: str = "") -> dict[str, Any]:
    """Погасить правку: note.resolved + автозакрытие заказов, если правок по этой нарезке/ролику больше нет."""
    note = next((n for n in E.find(NOTE_TYPES) if n["id"] == note_id), None)
    if not note:
        raise E.EventError(f"нет правки {note_id}")
    if status not in ("applied", "rejected"):
        raise E.EventError("status: applied или rejected")
    data: dict[str, Any] = {"note": note_id, "status": status, "what": what.strip()}
    if version:
        data["version"] = version
    ev = E.emit("note.resolved", note["subject"], data, actor=actor(), source="tools/factory note")
    return {"event": ev["id"], "subject": note["subject"], "closed": _close_orders(note["subject"], what)}


def resolve_all(subject: str, status: str, what: str, version: str = "") -> dict[str, Any]:
    """Погасить все непогашенные правки нарезки/ролика одним текстом."""
    ids = [n["id"] for n in pending() if n["subject"] == subject]
    if not ids:
        raise E.EventError(f"у {subject} нет непогашенных правок")
    out = [resolve(i, status, what, version) for i in ids]
    return {"resolved": ids, "closed": [c for o in out for c in o["closed"]]}
