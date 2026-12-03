"""Журнал событий Базы: создание события, проверка схемой, запись только добавлением (base/events/ГГГГ-ММ.jsonl).

Формат: knowledge/architecture/events-v1.md. Файл месяца выбирается по дате ЗАПИСИ (журнал отражает порядок записи),
время самого события — в поле `time`. Удаления и перезаписи нет: исправление = новое событие с `supersedes`.

Состояние журнала (id, номера правил/ошибок, кто кого исправил, кто какой файл/ссылку уже завёл) читается один раз за процесс
и обновляется при записи; если файлы журнала изменил другой процесс — перечитывается.
Здесь же решаются две общие вещи (а не в каждой команде):
  • номер: `rule:new`/`error:new` получает следующий номер; решение по правилу (`refs=[id предложения]`) — номер предложения;
  • личность рефа/исходника: один файл, ссылка или id ролика = одна запись (`reference.added`/`source.added`), повтор отклоняется.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import secrets
import threading
from collections.abc import Iterable, Iterator
from datetime import datetime
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from .paths import EVENTS_DIR, SCHEMA_FILE

SPEC = "factory-1"
NUMBERED = {"rule", "error"}  # сущности, номер которых выдаёт база: rule:new → rule:0007
MEDIA_TYPES = ("reference.added", "source.added")
DECISIONS = ("rule.approved", "rule.rejected")
_validator: Draft202012Validator | None = None


class EventError(ValueError):
    """Событие не прошло проверку схемы или правил журнала."""


class DuplicateEvent(EventError):
    """Такое событие (id) или такой реф/исходник (файл, ссылка) уже есть в журнале."""


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def make_id(time_iso: str, seed: str | None = None) -> str:
    """id по времени события; seed даёт постоянный id (импорт без дублей), иначе случайный хвост."""
    t = datetime.fromisoformat(time_iso)
    tail = hashlib.sha1(seed.encode()).hexdigest()[:4] if seed else secrets.token_hex(2)
    return f"ev-{t:%Y%m%d-%H%M%S}-{tail}"


def dumps(ev: dict[str, Any]) -> str:
    """Строка журнала (тот же формат в журнале и в отстойнике импорта)."""
    return json.dumps(ev, ensure_ascii=False, separators=(",", ":")) + "\n"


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
    """Снимок журнала: читатель не застаёт незавершённое добавление строки."""
    if not EVENTS_DIR.exists():
        return
    with (EVENTS_DIR / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        documents = _documents()
    yield from _parse_documents(documents)


def _documents() -> list[tuple[str, str]]:
    return [(f.name, f.read_text(encoding="utf-8")) for f in sorted(EVENTS_DIR.glob("*.jsonl"))]


def _parse_documents(documents: list[tuple[str, str]]) -> Iterator[tuple[dict[str, Any], str, int]]:
    for name, text in documents:
        for n, line in enumerate(text.splitlines(), 1):
            if line.strip():
                yield json.loads(line), name, n


def import_fingerprint(ev: dict[str, Any]) -> str | None:
    """Личность факта импорта. Новые события несут постоянный `data.import_key` (источник + строка): повтор узнаётся по нему,
    даже если сменились дата коммита или разбор. Старые (до 4.11 вечера, без ключа) — по содержимому: источник + тип + данные."""
    if not ev["actor"].startswith("import:") or ev.get("supersedes"):
        return None
    if key := ev["data"].get("import_key"):
        return f"key:{key}"
    raw = json.dumps([ev["actor"], ev.get("source"), ev["type"], ev["data"]], ensure_ascii=False, sort_keys=True)
    return "fp:" + hashlib.sha1(raw.encode()).hexdigest()[:16]


def _legacy_fingerprint(ev: dict[str, Any]) -> str | None:
    """Отпечаток содержимого без ключа — чтобы новое событие с ключом узнало старое, записанное без ключа."""
    if not ev["actor"].startswith("import:") or ev.get("supersedes"):
        return None
    data = {k: v for k, v in ev["data"].items() if k != "import_key"}
    raw = json.dumps([ev["actor"], ev.get("source"), ev["type"], data], ensure_ascii=False, sort_keys=True)
    return "fp:" + hashlib.sha1(raw.encode()).hexdigest()[:16]


def media_keys(data: dict[str, Any]) -> list[str]:
    """Ключи личности рефа/исходника: путь к файлу, ссылка, id ролика."""
    return [f"{k}:{data[k]}" for k in ("path", "url", "video_id") if data.get(k)]


class _Journal:
    """Сводка журнала в памяти: читается один раз, обновляется при записи."""

    def __init__(self) -> None:
        self.sig: tuple = ()
        self.subject_of: dict[str, str] = {}
        self.superseded: set[str] = set()
        self.max_no: dict[str, int] = {}
        self.media: dict[str, str] = {}  # ключ личности → subject
        self.imported: dict[str, str] = {}  # отпечаток содержимого импорта → id события
        self.alias: dict[str, str] = {}  # id отсеянного повтора → id оригинала (чтобы ссылки на повтор вели к оригиналу)
        self.decided: dict[str, str] = {}  # правило → id решения (решение по правилу принимается один раз)

    @staticmethod
    def signature() -> tuple:
        if not EVENTS_DIR.exists():
            return ()
        return tuple((f.name, f.stat().st_size, f.stat().st_mtime_ns) for f in sorted(EVENTS_DIR.glob("*.jsonl")))

    def fresh(self, *, locked: bool = False) -> _Journal:
        sig = self.signature()
        if sig != self.sig:
            new = _Journal()
            records = _parse_documents(_documents()) if locked else iter_events()
            for ev, _, _ in records:
                new.add(ev)
            new.sig = sig
            self.__dict__.update(new.__dict__)
        return self

    def add(self, ev: dict[str, Any]) -> None:
        self.subject_of[ev["id"]] = ev["subject"]
        if ev.get("supersedes"):
            self.superseded.add(ev["supersedes"])
        kind, _, rest = ev["subject"].partition(":")
        if kind in NUMBERED and rest.isdigit():
            self.max_no[kind] = max(self.max_no.get(kind, 0), int(rest))
        if ev["type"] in MEDIA_TYPES:
            for k in media_keys(ev["data"]):
                self.media.setdefault(k, ev["subject"])
        for fp in {import_fingerprint(ev), _legacy_fingerprint(ev)} - {None}:
            self.imported.setdefault(fp, ev["id"])
        if ev["type"] in DECISIONS:
            self.decided.setdefault(ev["subject"], ev["id"])


_J = _Journal()
_STATE_LOCK = threading.RLock()


def journal() -> _Journal:
    with _STATE_LOCK:
        return _J.fresh()


_LIVE: dict[str, Any] = {}


def _live_snapshot() -> dict[str, Any]:
    with _STATE_LOCK:
        j = journal()
        if _LIVE.get("sig") != j.sig:
            events = [ev for ev, _, _ in iter_events() if ev["id"] not in j.superseded]
            by_type: dict[str, list[dict[str, Any]]] = {}
            by_subject: dict[str, list[dict[str, Any]]] = {}
            for ev in events:
                by_type.setdefault(ev["type"], []).append(ev)
                by_subject.setdefault(ev["subject"], []).append(ev)
            _LIVE.update(sig=j.sig, evs=events, by_type=by_type, by_subject=by_subject)
        return _LIVE.copy()


def iter_live() -> Iterator[dict[str, Any]]:
    """События, которые никто не исправил (их и показывают поиск, векторы, таблицы сущностей)."""
    yield from _live_snapshot()["evs"]


def media_subject(data: dict[str, Any]) -> str | None:
    """Какой реф/исходник уже заведён на этот файл, ссылку или id ролика (или None)."""
    m = journal().media
    return next((m[k] for k in media_keys(data) if k in m), None)


def _resolve(ev: dict[str, Any], j: _Journal) -> None:
    """Номер для `rule:new`/`error:new`: решение по правилу берёт номер своего предложения, остальное — следующий."""
    kind, _, rest = ev["subject"].partition(":")
    if kind not in NUMBERED or rest != "new":
        return
    refs = [j.alias.get(r, r) for r in ev.get("refs", [])]
    linked = next((j.subject_of[r] for r in refs if j.subject_of.get(r, "").startswith(f"{kind}:")), None)
    if linked and ev["type"] in ("rule.approved", "rule.rejected", "rule.violated"):
        ev["subject"] = linked
    else:
        ev["subject"] = f"{kind}:{j.max_no.get(kind, 0) + 1:04d}"
    if ev["type"] in ("rule.approved", "rule.rejected", "rule.violated") and ev["data"].get("rule") in (None, "", "rule:new"):
        ev["data"]["rule"] = ev["subject"]


def _admit(ev: dict[str, Any], j: _Journal) -> None:
    # до подстановки номера: у повтора данные ещё с заглушкой rule:new
    seen = next((j.imported[f] for f in (import_fingerprint(ev), _legacy_fingerprint(ev)) if f and f in j.imported), None)
    if seen:
        j.alias[ev["id"]] = seen
        raise DuplicateEvent(f"этот факт уже перенесён: {seen}")
    _resolve(ev, j)
    check(ev)
    if ev["type"] in DECISIONS and ev["subject"] in j.decided and not ev.get("supersedes"):
        raise DuplicateEvent(f"по {ev['subject']} уже есть решение {j.decided[ev['subject']]}")
    if ev["id"] in j.subject_of:
        raise DuplicateEvent(f"событие {ev['id']} уже есть в журнале")
    if ev.get("supersedes") and ev["supersedes"] not in j.subject_of:
        raise EventError(f"supersedes: нет события {ev['supersedes']}")
    if ev["type"] in MEDIA_TYPES and not ev.get("supersedes"):
        other = next((j.media[k] for k in media_keys(ev["data"]) if k in j.media), None)
        if other and other != ev["subject"]:
            raise DuplicateEvent(f"этот файл/ссылка уже заведены как {other}")


def append_many(evs: Iterable[dict[str, Any]], *, skip_duplicates: bool = False) -> tuple[list[dict], list[str]]:
    """Проверить и дописать события одним открытием файла. Возвращает (записанные, пропущенные id).
    skip_duplicates=False — первый же повтор останавливает запись (уже записанное остаётся)."""
    written: list[dict] = []
    skipped: list[str] = []
    EVENTS_DIR.mkdir(parents=True, exist_ok=True)
    # блокировка: обработчик очереди и команда не должны писать одновременно (иначе одинаковые номера и пропущенные повторы)
    with _STATE_LOCK, (EVENTS_DIR / ".lock").open("a") as lock, (EVENTS_DIR / f"{datetime.now():%Y-%m}.jsonl").open("a", encoding="utf-8") as fh:
        fcntl.flock(lock, fcntl.LOCK_EX)
        j = _J.fresh(locked=True)
        for ev in evs:
            try:
                _admit(ev, j)
            except DuplicateEvent:
                if not skip_duplicates:
                    raise
                skipped.append(ev["id"])
                continue
            fh.write(dumps(ev))
            j.add(ev)
            written.append(ev)
        fh.flush()
        j.sig = j.signature()  # под блокировкой: чужих записей между чтением и этим местом быть не могло
    return written, skipped


def append(ev: dict[str, Any]) -> None:
    append_many([ev])


def build(type_: str, subject: str, data: dict[str, Any], *, actor: str, time: str | None = None,
          workspace: str = "own", refs: list[str] | None = None, source: str | None = None,
          supersedes: str | None = None, seed: str | None = None) -> dict[str, Any]:
    """Собрать событие (без записи). subject вида `rule:new` получит номер при записи."""
    time = time or now_iso()
    if seed and actor.startswith("import:"):
        data = {**data, "import_key": seed}  # постоянная личность факта импорта (источник + строка)
    ev: dict[str, Any] = {"specversion": SPEC, "id": make_id(time, seed), "type": type_, "time": time, "actor": actor,
                          "workspace": workspace, "subject": subject, "data": data}
    if refs:
        ev["refs"] = refs
    if source:
        ev["source"] = source
    if supersedes:
        ev["supersedes"] = supersedes
    return ev


def emit(type_: str, subject: str, data: dict[str, Any], **kw: Any) -> dict[str, Any]:
    """Собрать и записать событие (для команд завода). Возвращает записанное событие."""
    ev = build(type_, subject, data, **kw)
    append(ev)
    return ev


def find(types: str | tuple[str, ...], subject: str | None = None) -> list[dict[str, Any]]:
    """Живые события нужного типа (и сущности), в порядке записи."""
    types = (types,) if isinstance(types, str) else types
    snapshot = _live_snapshot()
    if subject is not None:
        return [ev for ev in snapshot["by_subject"].get(subject, ()) if ev["type"] in types]
    if len(types) == 1:
        return list(snapshot["by_type"].get(types[0], ()))
    return [ev for ev in snapshot["evs"] if ev["type"] in types]

