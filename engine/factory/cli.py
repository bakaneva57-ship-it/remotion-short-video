"""Команды завода `factory` (Click). Список и правила: knowledge/architecture/cli-v1.md.

Общее: --json печатает отчёт {command, ok, outputs, events, seconds, warnings}; коды выхода 0 успех, 1 ошибка,
2 проверка не пройдена, 3 нужен «да» на трату. Удалений нет.
"""
from __future__ import annotations

import json
import sys
import time
from typing import Any

import click

from . import events as ev_mod


class Report:
    """Отчёт команды: печатается текстом или JSON (--json)."""

    def __init__(self, command: str, as_json: bool):
        self.data: dict[str, Any] = {"command": command, "ok": True, "outputs": [], "events": [], "warnings": []}
        self.as_json = as_json
        self.t0 = time.monotonic()

    def say(self, text: str) -> None:
        if not self.as_json:
            click.echo(text)

    def done(self, code: int = 0) -> None:
        self.data["seconds"] = round(time.monotonic() - self.t0, 2)
        self.data["ok"] = code == 0
        if self.as_json:
            click.echo(json.dumps(self.data, ensure_ascii=False, indent=1))
        sys.exit(code)


json_opt = click.option("--json", "as_json", is_flag=True, help="отчёт в JSON")


@click.group(help="Контент-завод: База и конвейер. Подробно: knowledge/architecture/cli-v1.md")
def main() -> None:
    pass


@main.group(help="База: журнал событий, индекс, поиск, правила")
def base() -> None:
    pass


@base.command("add", help="Записать событие(я) из JSON/JSONL-файла или stdin (-), с проверкой схемы")
@click.argument("src", type=click.File("r"))
@json_opt
def base_add(src, as_json: bool) -> None:
    rep = Report("base add", as_json)
    text = src.read().strip()
    items = [json.loads(text)] if text.startswith("{") and "\n{" not in text else [json.loads(x) for x in text.splitlines() if x.strip()]
    for item in items:
        try:
            ev_mod.append(item)
        except ev_mod.EventError as e:
            rep.data["warnings"].append(str(e))
            rep.say(f"ОТКЛОНЕНО {item.get('id', '?')}: {e}")
            rep.done(1)
        rep.data["events"].append(item["id"])
        rep.say(f"записано {item['id']} {item['type']} {item['subject']}")
    rep.done(0)


@base.command("rebuild", help="Пересобрать индекс (SQLite + поиск) из журнала с нуля")
@json_opt
def base_rebuild(as_json: bool) -> None:
    from . import index
    rep = Report("base rebuild", as_json)
    counts = index.rebuild()
    rep.data["counts"] = counts
    rep.say(f"индекс собран: {sum(counts.values())} событий")
    for t, n in sorted(counts.items()):
        rep.say(f"  {t}: {n}")
    rep.done(0)


@base.command("search", help="Поиск по базе (по началу слов): tools/factory base search \"плашки лесенкой\"")
@click.argument("query")
@click.option("--type", "type_", help="только события этого типа, например rule.proposed")
@click.option("--limit", default=20, show_default=True)
@json_opt
def base_search(query: str, type_: str | None, limit: int, as_json: bool) -> None:
    from . import index
    rep = Report("base search", as_json)
    hits = index.search(query, limit=limit, type_=type_)
    rep.data["hits"] = hits
    for h in hits:
        rep.say(f"{h['time'][:10]}  {h['type']:<22} {h['subject']:<40} {h['snip']}")
    rep.say(f"найдено: {len(hits)}")
    rep.done(0)


@base.command("stats", help="Сколько чего в базе")
@json_opt
def base_stats(as_json: bool) -> None:
    from . import index
    rep = Report("base stats", as_json)
    st = index.stats()
    rep.data["stats"] = st
    for k, v in st.items():
        rep.say(f"{k}: {v}")
    rep.done(0)


@base.command("rules", help="Правила: все или по статусу (--pending = ждут утверждения)")
@click.option("--pending", is_flag=True)
@click.option("--status", type=click.Choice(["proposed", "approved", "rejected"]))
@json_opt
def base_rules(pending: bool, status: str | None, as_json: bool) -> None:
    from . import index
    rep = Report("base rules", as_json)
    rows = index.rules("proposed" if pending else status)
    rep.data["rules"] = rows
    for r in rows:
        rep.say(f"{r['id']}  [{r['status']}]  {r['scope']}  {r['text']}")
    rep.say(f"всего: {len(rows)}")
    rep.done(0)


@base.command("rule", help="Решение пользователя по правилу: tools/factory base rule approve rule:0001")
@click.argument("decision", type=click.Choice(["approve", "reject"]))
@click.argument("rule_id")
@click.option("--reason", default="", help="почему (для reject обязательно)")
@click.option("--by", "actor", default="user", show_default=True, help="кто решил (user — решение пользователя)")
@json_opt
def base_rule(decision: str, rule_id: str, reason: str, actor: str, as_json: bool) -> None:
    from . import index
    rep = Report("base rule", as_json)
    found = [r for r in index.rules() if r["id"] == rule_id]
    if not found:
        rep.say(f"нет правила {rule_id}")
        rep.done(1)
    if found[0]["status"] != "proposed":
        rep.say(f"{rule_id} уже {found[0]['status']}")
        rep.done(1)
    if decision == "reject" and not reason:
        rep.say("для отклонения нужна причина: --reason")
        rep.done(1)
    data = {"rule": rule_id} if decision == "approve" else {"rule": rule_id, "reason": reason}
    e = ev_mod.emit(f"rule.{'approved' if decision == 'approve' else 'rejected'}", rule_id, data,
                    actor=actor, refs=[found[0]["proposed"]])
    index.rebuild()
    rep.data["events"].append(e["id"])
    rep.say(f"{rule_id}: {'утверждено' if decision == 'approve' else 'отклонено'} ({e['id']})")
    rep.done(0)


if __name__ == "__main__":
    main()
