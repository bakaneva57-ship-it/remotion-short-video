"""Заказы работы из Студии (studio-work-v0.1): «Отдать в работу» → Claude берёт → этапы с прогнозом → готово.

Заказ — событие work.requested, ход — work.updated (этап, к какому времени готово). Сторож `wait` держит открытый чат
наготове: отмечается в .cache/claude.alive и выходит, когда появился заказ, который ещё никто не взял, — Claude
просыпается (выход фоновой задачи) и берёт заказ командой take. Закрытый чат Студия видит по старой отметке.
"""
from __future__ import annotations

import os

import time
from datetime import datetime, timedelta
from typing import Any

from . import events as E
from .storage import serialized
from .paths import CACHE, EVENTS_DIR

ALIVE = CACHE / "claude.alive"
ALIVE_SEC = 90  # отметка сторожа свежее — «Claude на связи»
STAGES = {"taken": "Claude взял", "plan": "план и вставки", "render": "рендер черновика", "checker": "Проверяющий",
          "critic": "Критик", "done": "готово", "failed": "не вышло", "waiting": "в очереди"}
WORK_STAGES = ["plan", "render", "checker", "critic"]  # этапы, которые проходит каждая переделка
DEFAULT_MIN = 45  # прогноз, пока нет истории готовых заказов


def _t(iso: str) -> datetime:
    return datetime.fromisoformat(iso)


def alive() -> bool:
    try:
        return time.time() - ALIVE.stat().st_mtime < ALIVE_SEC
    except FileNotFoundError:
        return False


def requests() -> list[dict[str, Any]]:
    """Заказы с их ходом: [{event, updates[]}], старые первыми."""
    reqs = {ev["id"]: {"event": ev, "updates": []} for ev in E.find("work.requested")}
    for up in E.find("work.updated"):
        if up["data"]["request"] in reqs:
            reqs[up["data"]["request"]]["updates"].append(up)
    return list(reqs.values())


def untaken() -> list[dict[str, Any]]:
    return [r["event"] for r in requests() if not r["updates"]]


def typical_minutes() -> float:
    """Сколько обычно идёт заказ от «Отдать в работу» до «готово» (среднее прошлых), иначе DEFAULT_MIN."""
    spans = [(_t(d["time"]) - _t(r["event"]["time"])).total_seconds() / 60
             for r in requests() for d in r["updates"] if d["data"]["stage"] == "done"]
    return round(sum(spans) / len(spans), 1) if spans else DEFAULT_MIN


def _orders_file(*args, **kwargs):
    E.EVENTS_DIR.mkdir(parents=True, exist_ok=True)
    return E.EVENTS_DIR / "work-orders"


@serialized(_orders_file)
def request_if_idle(subject: str, kind: str, items: list[str], note: str = "") -> dict[str, Any] | None:
    if open_order(subject):
        return None
    return request(subject, kind, items, note)


def request(subject: str, kind: str, items: list[str], note: str = "") -> dict[str, Any]:
    return E.emit("work.requested", subject, {"kind": kind, "items": items, **({"note": note} if note else {})},
                  actor="user", source="Студия: отдать в работу")


@serialized(_orders_file)
def update(request_id: str, stage: str, eta_min: float | None = None, note: str = "", actor: str = "",
           force: bool = False) -> dict[str, Any]:
    req = next((r["event"] for r in requests() if r["event"]["id"] == request_id), None)
    if not req:
        raise E.EventError(f"нет заказа {request_id}")
    if stage not in STAGES:
        raise E.EventError(f"нет этапа {stage}; есть: {', '.join(STAGES)}")
    if stage == "taken" and any(r["updates"] for r in requests() if r["event"]["id"] == request_id) and not force:
        raise E.EventError(f"заказ {request_id} уже взят (другим чатом или скриптом) — не берём второй раз")
    data: dict[str, Any] = {"request": request_id, "stage": stage}
    if eta_min is not None:
        data["eta"] = (datetime.now().astimezone() + timedelta(minutes=eta_min)).isoformat(timespec="seconds")
    if note:
        data["note"] = note
    if not actor:  # FACTORY_ACTOR=codex у Codex → script:codex (видно в Студии, кто работает)
        a = os.environ.get("FACTORY_ACTOR", "claude").strip().lower()
        actor = "claude" if a in ("", "claude") else f"script:{a}"
    ev = E.emit("work.updated", req["subject"], data, actor=actor, source="tools/factory work")
    if stage == "done":
        _follow_up(req)
    return ev


def _follow_up(req: dict[str, Any]) -> None:
    """Правки и ответы, пришедшие, пока заказ был в работе, сами открывают следующий заказ (11.11 п. 39: ничего не теряется)."""
    from . import notes as N
    if open_order(req["subject"]):
        return
    pend = {n["id"] for n in N.pending()}
    taken = {i for r in requests() for i in r["event"]["data"].get("items", [])}
    # 16.11: ответ, данный до последнего черновика, уже в нём учтён — пустой заказ «ждёт Claude» по сданному ролику не открываем
    last_draft = max((v["time"] for v in E.find("video.version_rendered", req["subject"])), default="")
    later = [e["id"] for e in E.find(("feedback.said", "question.answered"), req["subject"])
             if e["actor"] == "user" and e["time"] > req["time"] and e["data"].get("kind") != "like"
             and (e["id"] in pend if e["type"] == "feedback.said" else e["id"] not in taken and e["time"] > last_draft)]
    if later:
        E.emit("work.requested", req["subject"], {"kind": "rework", "items": later, "note": "пришло, пока шёл прошлый заказ"},
               actor="claude", source="tools/factory work: следующий заказ")


def status(subject: str) -> dict[str, Any] | None:
    """Для Студии: последний заказ по ролику — этап, этапы по порядку, к какому времени готово, просрочка, Claude на связи."""
    mine = [r for r in requests() if r["event"]["subject"] == subject]
    if not mine:
        return None
    r = mine[-1]
    ups = r["updates"]
    stage = ups[-1]["data"]["stage"] if ups else "requested"
    eta = next((u["data"]["eta"] for u in reversed(ups) if u["data"].get("eta")), None)
    # 16.11 (ревизия Г1): выдуманное время убрано («через 999 мин») — срок показываем, только когда Claude его назвал
    seen = {u["data"]["stage"] for u in ups}
    steps = [{"stage": s, "name": STAGES[s], "state": "done" if s in seen and s != stage else "now" if s == stage else "next"}
             for s in WORK_STAGES]
    if stage == "done":
        steps = [{**s, "state": "done"} for s in steps]
    now = datetime.now().astimezone()
    return {"request": r["event"]["id"], "requested": r["event"]["time"], "kind": r["event"]["data"]["kind"],
            "items": len(r["event"]["data"].get("items", [])), "stage": stage,
            "stage_name": "ждёт Claude" if stage == "requested" else STAGES[stage],
            "note": ups[-1]["data"].get("note", "") if ups else "", "updated": ups[-1]["time"] if ups else None,
            "eta": eta, "overdue": bool(eta and stage not in ("done", "failed") and _t(eta) < now),
            "steps": steps, "claude_alive": alive()}


def _journal_mtime() -> float:
    return max((f.stat().st_mtime for f in EVENTS_DIR.glob("*.jsonl")), default=0.0)


def wait(poll: float = 2.0, beat: float = 20.0) -> list[dict[str, Any]]:
    """Сторож: отмечаться каждые beat с, вернуть невзятые заказы, как только они есть (журнал перечитывается при изменении)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    last_beat, seen_mtime = 0.0, -1.0
    while True:
        if time.time() - last_beat >= beat:
            ALIVE.touch()
            last_beat = time.time()
        m = _journal_mtime()
        if m != seen_mtime:
            seen_mtime = m
            found = untaken()
            if found:
                return found
        time.sleep(poll)


def brief(request_id: str) -> dict[str, Any]:
    """Всё, что нужно дежурному чату по заказу, одним ответом: ролик, его план, правки и ответы с секундами и привязкой."""
    r = next((r for r in requests() if r["event"]["id"] == request_id), None)
    if not r:
        raise E.EventError(f"нет заказа {request_id}")
    subj, items = r["event"]["subject"], set(r["event"]["data"].get("items", []))
    evs = [e for e in E.find(("feedback.said", "question.answered", "decision.recorded"), subj) if e["id"] in items]
    asked = {q["id"]: q["data"] for q in E.find("question.asked", subj)}
    out = []
    for e in evs:
        d = e["data"]
        if e["type"] == "question.answered":
            q = asked.get(d["question"], {})
            out.append({"kind": "ответ", "at": q.get("at"), "question": q.get("text"), "text": d["text"], "pick": d.get("pick")})
        elif e["type"] == "decision.recorded":
            out.append({"kind": "решение", "text": d.get("quote")})
        else:
            out.append({"kind": "правка", "at": d.get("at") or d.get("timecode"), "target": d.get("target"), "text": d["quote"]})
    last = next((v for v in reversed(E.find("video.version_rendered", subj))), None)
    from . import notes as N  # 11.11 вечер: заказ = ролик; в нём ВСЕ её непогашенные правки, а не только снятые в момент заказа
    pend = [{"id": n["id"], "time": n["time"][:16], "at": n["data"].get("at") or n["data"].get("timecode"), "text": n["data"].get("quote", "")}
            for n in N.pending() if N._order_subject(n["subject"]) == subj]
    return {"request": request_id, "subject": subj, "kind": r["event"]["data"]["kind"], "note": r["event"]["data"].get("note", ""),
            "version": last["data"] if last else None, "items": out, "pending_notes": pend}


def open_order(subject: str) -> dict[str, Any] | None:
    """Незакрытый заказ по ролику (последний), если есть."""
    for r in reversed(requests()):
        if r["event"]["subject"] == subject and (not r["updates"] or r["updates"][-1]["data"]["stage"] not in ("done", "failed")):
            return r["event"]
    return None
