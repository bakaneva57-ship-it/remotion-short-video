"""Недельный разбор прорех по Базе, рецензиям и «Граблям»."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from . import events, taste, work
from .paths import FACTORY, KNOWLEDGE

DECISIONS = "## Решения: заполняет Claude"
DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2}|\d{1,2}\.\d{1,2}(?:\.\d{4})?)(?![\d.])")


def _entry_date(heading: str, today: date) -> date | None:
    match = DATE.search(heading)
    if match is None:
        return None
    value = match[0]
    try:
        if "-" in value:
            return date.fromisoformat(value)
        day, month, *year = map(int, value.split("."))
        result = date(year[0] if year else today.year, month, day)
        if not year and result > today:
            return result.replace(year=today.year - 1)
        return result
    except ValueError:
        return None


def _reviews(since: datetime, until: datetime) -> tuple[dict[tuple[str, str], list[str]], list[str]]:
    blockers = defaultdict(list)
    errors = []
    for path in sorted(FACTORY.rglob("critic/taste.json")):
        relative = path.relative_to(FACTORY).as_posix()
        try:
            if not since.timestamp() <= path.stat().st_mtime <= until.timestamp():
                continue
            review = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(review, dict):
                raise ValueError("ожидался объект рецензии")
            items = review.get("blockers")
            if items is None:
                items = []
            if not isinstance(items, list):
                raise ValueError("ожидался список blockers")
        except (OSError, ValueError) as exc:
            errors.append(f"`{relative}` · {exc}")
            continue
        identity = json.dumps(review, ensure_ascii=False, sort_keys=True)
        for item in dict.fromkeys(str(item).strip() for item in items if item):
            if item:
                blockers[identity, item].append(relative)
    return blockers, errors


def _line(value: str) -> str:
    return " ".join(value.split())


def _section(title: str, items: list[str]) -> list[str]:
    return ["", f"## {title}", "", *([f"- {item}" for item in items] or ["Нет записей за период."])]


def run(days: int) -> dict:
    now = datetime.now().astimezone()
    start = now.date() - timedelta(days=days - 1)
    since = datetime.combine(start, datetime.min.time()).astimezone()

    def in_period(value: str) -> bool:
        return since.timestamp() <= datetime.fromisoformat(value).timestamp() <= now.timestamp()

    feedback = defaultdict(list)
    for event in events.find("feedback.said"):
        data = event["data"]
        if event["actor"] != "user" or not in_period(event["time"]):
            continue
        quote = data["quote"].strip()
        kind = data.get("kind")
        if kind not in ("fix", "dislike") and (len(quote) < 4 or quote.lower().startswith(taste.SKIP)
                                                or taste._sign(quote, kind) != "нет"):
            continue
        for theme in taste._theme(quote):
            feedback[theme].append(f'`{event["id"]}` · {event["subject"]} · «{_line(quote)}»')

    blockers, errors = _reviews(since, now)
    critic = defaultdict(list)
    for (_, blocker), paths in blockers.items():
        files = ", ".join(f"`{path}`" for path in paths)
        for theme in taste._theme(blocker):
            critic[theme].append(f"{_line(blocker)} · {files}")

    stalled = []
    for request in work.requests():
        event = request["event"]
        if not in_period(event["time"]):
            continue
        latest = max(
            (update for update in request["updates"] if in_period(update["time"])),
            key=lambda update: datetime.fromisoformat(update["time"]).timestamp(),
            default=event,
        )
        stage = latest["data"]["stage"] if latest is not event else "requested"
        idle = now.timestamp() - datetime.fromisoformat(latest["time"]).timestamp()
        if stage not in ("done", "failed") and idle > 3600:
            stalled.append(f'`{event["id"]}` · {event["subject"]} · {stage} · с {latest["time"]} · {idle / 3600:.1f} ч')

    pitfalls = []
    for line in (KNOWLEDGE / "pitfalls.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("##") and not line.startswith("###"):
            heading = line[2:].strip()
            recorded = _entry_date(heading, now.date())
            if recorded and start <= recorded <= now.date():
                pitfalls.append(heading)

    agree = taste.agree(since=since, until=now, write=False)
    share = f'{agree["share"]:.0%}' if agree["share"] is not None else "нет пар для сравнения"

    counts = Counter({theme: len(feedback[theme]) + len(critic[theme]) for theme, _ in taste.THEMES})
    counts["заказы без движения"] = len(stalled)
    top = sorted((name for name in counts if counts[name]), key=lambda name: (-counts[name], name))[:3]
    top_lines = [f"{name} — {counts[name]}" for name in top]
    lines = ["# Работа над ошибками", "", f"Период **{start:%d.%m.%Y}–{now:%d.%m.%Y}**, срез {now:%H:%M %z}.",
             "", "Частота по [правилам протокола](../architecture/retro-v0.1.md)."]
    lines += _section("Три главные прорехи", top_lines)
    for title, groups in (("Правки Даши по темам", feedback), ("Блокеры Критика по темам", critic)):
        lines += ["", f"## {title}"]
        if not any(groups.values()):
            lines += ["", "Нет записей за период."]
        for theme, items in sorted(groups.items()):
            if items:
                lines += ["", f"### {theme} ({len(items)})", "", *(f"- {item}" for item in items)]
    lines += _section("Заказы без движения больше часа", stalled)
    lines += _section("Новые записи в «Граблях»", pitfalls)
    lines += _section("Результат taste agree", [
        f'Совпало {agree["match"]} из {agree["judged"]} ({share}).',
        f'Промахов {agree["judged"] - agree["match"]}. Без рецензии до правки {agree["nodata"]}.',
    ])
    if errors:
        lines += _section("Файлы рецензий с ошибками чтения", errors)

    path = KNOWLEDGE / "research" / f"{now.date()}-работа-над-ошибками.md"
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    _, _, decisions = old.partition(f"\n{DECISIONS}\n")
    path.write_text("\n".join([*lines, "", DECISIONS]) + "\n" + decisions, encoding="utf-8")
    return {"file": str(path.relative_to(FACTORY)), "top": top_lines, "review_errors": len(errors)}
