"""Журнал событий Базы: создание события, проверка схемой, запись только добавлением (base/events/ГГГГ-ММ.jsonl).

Формат: knowledge/architecture/events-v1.md. Файл месяца выбирается по дате ЗАПИСИ (журнал отражает порядок записи),
время самого события — в поле `time`. Удаления и перезаписи нет: исправление = новое событие с `supersedes`.
"""
from __future__ import annotations

import hashlib
import json
import re
import secrets
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from .paths import EVENTS_DIR, SCHEMA_FILE

SPEC = "factory-1"
NUMBERED = {"rule", "error"}  # сущности, номер которых выдаёт база: rule:new → rule:0007
_validator: Draft202012Validator | None = None


class EventError(ValueError):
    """Событие не прошло проверку схемы или правил журнала."""


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def make_id(time_iso: str, seed: str | None = None) -> str:
    """id по времени события; seed даёт постоянный id (импорт без дублей), иначе случайный хвост."""
    t = datetime.fromisoformat(time_iso)
    tail = hashlib.sha1(seed.encode()).hexdigest()[:4] if seed else secrets.token_hex(2)
    return f"ev-{t:%Y%m%d-%H%M%S}-{tail}"


def validator() -> Draft202012Validator:
    global _validator
    if _validator is None:
        _validator = Draft202012Validator(json.loads(SCHEMA_FILE.read_text()), format_checker=FormatChecker())
    return _validator


def check(ev: dict[str, Any]) -> None:
    errors = sorted(validator().iter_errors(ev), key=lambda e: list(e.path))
    if errors:
        raise EventError("; ".join(f"{'/'.join(map(str, e.path)) or 'событие'}: {e.message}" for e in errors))


def iter_events() -> Iterator[tuple[dict[str, Any], str, int]]:
    """Все события в порядке записи: (событие, файл, номер строки)."""
    if not EVENTS_DIR.exists():
        return
    for f in sorted(EVENTS_DIR.glob("*.jsonl")):
        for n, line in enumerate(f.read_text().splitlines(), 1):
            if line.strip():
                yield json.loads(line), f.name, n


def known_ids() -> set[str]:
    return {ev["id"] for ev, _, _ in iter_events()}


def _next_number(kind: str) -> str:
    pat = re.compile(rf"^{kind}:(\d+)$")
    nums = [int(m.group(1)) for ev, _, _ in iter_events() if (m := pat.match(ev["subject"]))]
    return f"{kind}:{max(nums, default=0) + 1:04d}"


def build(type_: str, subject: str, data: dict[str, Any], *, actor: str, time: str | None = None,
          workspace: str = "own", refs: list[str] | None = None, source: str | None = None,
          supersedes: str | None = None, seed: str | None = None) -> dict[str, Any]:
    """Собрать событие (без записи). subject вида `rule:new` получит следующий номер при записи."""
    time = time or now_iso()
    ev: dict[str, Any] = {"specversion": SPEC, "id": make_id(time, seed), "type": type_, "time": time, "actor": actor,
                          "workspace": workspace, "subject": subject, "data": data}
    if refs:
        ev["refs"] = refs
    if source:
        ev["source"] = source
    if supersedes:
        ev["supersedes"] = supersedes
    return ev


def append(ev: dict[str, Any], *, skip_existing: bool = False) -> bool:
    """Проверить и дописать событие в журнал. False — такой id уже есть и skip_existing=True."""
    kind, _, rest = ev["subject"].partition(":")
    if kind in NUMBERED and rest == "new":
        ev["subject"] = _next_number(kind)
    check(ev)
    ids = known_ids()
    if ev["id"] in ids:
        if skip_existing:
            return False
        raise EventError(f"событие {ev['id']} уже есть в журнале")
    if ev.get("supersedes") and ev["supersedes"] not in ids:
        raise EventError(f"supersedes: нет события {ev['supersedes']}")
    EVENTS_DIR.mkdir(parents=True, exist_ok=True)
    target: Path = EVENTS_DIR / f"{datetime.now():%Y-%m}.jsonl"
    with target.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(ev, ensure_ascii=False, separators=(",", ":")) + "\n")
    return True


def emit(type_: str, subject: str, data: dict[str, Any], **kw: Any) -> dict[str, Any]:
    """Собрать и записать событие (для команд завода). Возвращает записанное событие."""
    ev = build(type_, subject, data, **kw)
    append(ev)
    return ev
