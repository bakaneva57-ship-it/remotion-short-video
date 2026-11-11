"""Правила слоями: загрузка в Базу и сбор одного списка правил на ролик (knowledge/architecture/rules-layers-v0.1.md).

Слои по области правила (`scope`): factory (все ролики) → format:<имя> → style:<имя> → video:<имя>.
Запрет (`kind: ban`) действует всегда; параметр (`kind: param`) перекрывается более узким слоем с тем же `key`.
В сбор идут только утверждённые правила с полем `key` (поколение 11.11); прежние 60 правил остаются в Базе как история.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import events as ev_mod
from . import index

SOURCE = "knowledge/rules/layers.json"
LAYER_NAMES = ["База (все ролики)", "Формат", "Стиль", "Ролик"]


def layer_of(scope: str) -> int:
    return 0 if scope == "factory" else {"format": 1, "style": 2, "video": 3}[scope.split(":", 1)[0]]


def _check(spec: str, text: str) -> dict[str, Any]:
    kind, _, script = spec.partition(":")
    if kind == "auto":
        return {"kind": "auto", "script": script, "params": {}}
    return {"kind": kind, "question": text}


def keyed() -> dict[tuple[str, str], dict[str, Any]]:
    """Живые правила с ключом: (scope, key) → {id, text, kind, check, status}. Позднее предложение с тем же ключом заменяет раннее."""
    status = {r["id"]: r["status"] for r in index.rules()}
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for ev in ev_mod.find("rule.proposed"):
        d = ev["data"]
        if d.get("key"):
            out[(d["scope"], d["key"])] = {"id": ev["subject"], "event": ev["id"], "text": d["text"], "kind": d.get("kind", "ban"),
                                           "check": d["check"], "status": status.get(ev["subject"], "proposed"),
                                           "scope": d["scope"], "key": d["key"], "basis": d.get("basis", "")}
    return out


def load(path: Path) -> tuple[int, int]:
    """Записать правила из файла: новое — предложить и утвердить; уже записанное (тот же scope+key и текст) пропустить;
    изменённый текст — новое правило с тем же ключом: в сбор идёт последнее, прежнее остаётся в Базе. Возвращает (добавлено, пропущено)."""
    have = keyed()
    added = skipped = 0
    last: dict[tuple[str, str], dict[str, Any]] = {}  # 11.11: строка с тем же ключом ниже в файле заменяет верхнюю (поле replaces)
    for r in json.loads(path.read_text(encoding="utf-8"))["rules"]:
        last[(r["scope"], r["key"])] = r
    for r in last.values():
        old = have.get((r["scope"], r["key"]))
        if old and old["text"] == r["text"] and old.get("check") == _check(r["check"], r["text"]):  # 11.11: и проверка тоже
            skipped += 1
            continue
        data = {"text": r["text"], "evidence": [], "scope": r["scope"], "check": _check(r["check"], r["text"]),
                "key": r["key"], "kind": r["kind"], "basis": r.get("basis", "")}
        prop = ev_mod.emit("rule.proposed", "rule:new", data, actor="claude", source=SOURCE)
        approve = {"rule": prop["subject"]}
        if not r.get("answer"):
            approve["historical"] = True  # её прежние слова, собранные описью; новым ответом не подтверждалось
        ev_mod.emit("rule.approved", prop["subject"], approve, actor="user", refs=[prop["id"]], source=SOURCE)
        added += 1
    index.rebuild()
    return added, skipped


def video_style(video_id: str) -> str | None:
    made = ev_mod.find("video.created", video_id)
    return made[-1]["data"].get("style") if made else None


def compile_for(fmt: str | None, style: str | None, video: str | None) -> list[dict[str, Any]]:
    """Один список правил: слой 0 + формат + стиль + ролик. Параметр узкого слоя заменяет параметр широкого с тем же ключом."""
    scopes = ["factory"] + [s for s in (f"format:{fmt}" if fmt else None, style, video) if s]
    picked: dict[str, dict[str, Any]] = {}
    bans: list[dict[str, Any]] = []
    for scope in scopes:
        for (sc, key), r in keyed().items():
            if sc != scope or r["status"] != "approved":
                continue
            row = {**r, "layer": layer_of(sc)}
            if r["kind"] == "ban":
                bans.append(row)
            else:
                if key in picked:
                    row["overrides"] = picked[key]["id"]
                picked[key] = row
    return sorted(bans + list(picked.values()), key=lambda r: (r["layer"], r["kind"] != "ban", r["id"]))


def who_checks(check: dict[str, Any]) -> str:
    return {"auto": f"код ({check.get('script')})", "critic": "Критик", "manual": "до монтажа / она"}[check["kind"]]


def render(rows: list[dict[str, Any]], title: str) -> str:
    out = [f"# {title}", ""]
    for layer in range(4):
        part = [r for r in rows if r["layer"] == layer]
        if not part:
            continue
        out.append(f"## {LAYER_NAMES[layer]}")
        for r in part:
            mark = "ЗАПРЕТ" if r["kind"] == "ban" else "параметр"
            over = f" (заменяет {r['overrides']})" if r.get("overrides") else ""
            out.append(f"- [{r['id']}] {mark}: {r['text']} — проверяет: {who_checks(r['check'])}{over}")
        out.append("")
    return "\n".join(out)
