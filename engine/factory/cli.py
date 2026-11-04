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


if __name__ == "__main__":
    main()
