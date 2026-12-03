"""Собрать недельную сводку из экспорта аналитики Claude для страницы «Сводка»."""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from factory.paths import KNOWLEDGE
from factory.storage import atomic_text

BRAND_ID = 8241890
MSK = timezone(timedelta(hours=3))
PLATFORMS = ("Instagram", "TikTok bak_dar", "YouTube", "Facebook", "LinkedIn", "Threads")
METRICS = ("views", "completions", "followers")


def timestamp(value: str) -> datetime:
    result = datetime.fromisoformat(value)
    if result.utcoffset() is None:
        raise ValueError("У даты и времени требуется часовой пояс")
    return result.astimezone(MSK)


def title(value: str) -> str:
    return " ".join(value.split()).replace("[", "(").replace("]", ")")


def make_template(end: date) -> dict:
    start = end - timedelta(days=6)
    platforms = {
        name: {
            "source": "Локальный журнал Threads" if name == "Threads" else "Metricool MCP",
            "status": "Ожидаются данные аналитики",
            "inventory_verified": False,
            **dict.fromkeys(METRICS),
            "posts": [],
        }
        for name in PLATFORMS
    }
    for post in json.loads((KNOWLEDGE / "threads.json").read_text())["posts"]:
        published_at = post.get("published_at")
        if post["status"] == "published" and published_at and start <= timestamp(published_at).date() <= end:
            platforms["Threads"]["posts"].append({
                "id": post["id"],
                "title": title(post["text"])[:100],
                "url": post.get("url"),
                "published_at": published_at,
                "format": "text",
                **dict.fromkeys((*METRICS, "views_first_24h")),
            })
    return {
        "brand_id": BRAND_ID,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "measured_at": None,
        "platforms": platforms,
        "findings": [None, None, None],
    }


def metric(item: dict, key: str) -> str:
    value = item[key]
    if value is None:
        return "—"
    number, label = value["value"], value["label"]
    unit = value.get("unit", "count")
    if unit == "percent" and key == "completions":
        valid = type(number) in (int, float) and math.isfinite(number) and 0 <= number <= 100
        display = f"{number} %" if valid else ""
    else:
        valid = unit == "count" and type(number) is int and (number >= 0 or key == "followers")
        display = f"{number:,}".replace(",", " ") if valid else ""
    if not valid or not label.strip():
        raise ValueError(f"Некорректная метрика {key}")
    return f"{display} ({title(label)})"


def post_name(post: dict) -> str:
    name, url = title(post["title"]), post["url"]
    if url:
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or any(c.isspace() or c in "()" for c in url):
            raise ValueError(f"Некорректная ссылка публикации {post['id']}")
        return f"[{name}]({url})"
    return name


def render(report: dict) -> str:
    start, end = (date.fromisoformat(report[k]) for k in ("start", "end"))
    platforms, findings = report["platforms"], report["findings"]
    if (end - start).days != 6 or report["brand_id"] != BRAND_ID or set(platforms) != set(PLATFORMS):
        raise ValueError("Требуются семь дней, бренд 8241890 и все шесть площадок")
    if len(findings) != 3:
        raise ValueError("Требуются три поля для выводов")
    measured = timestamp(report["measured_at"]) if report["measured_at"] else None
    lines = [
        f"# {start:%d.%m.%Y} – {end:%d.%m.%Y} (МСК)",
        f"Замер {measured:%d.%m.%Y %H:%M} МСК" if measured else "Замер аналитики ожидается.",
        "— означает, что метрика недоступна или ещё не получена.",
        "Итоги аккаунтов за неделю могут включать просмотры прошлых публикаций.",
    ]
    ranking = []
    for name in PLATFORMS:
        platform = platforms[name]
        posts = platform["posts"]
        verified = platform["inventory_verified"]
        if type(verified) is not bool:
            raise ValueError("inventory_verified должен быть true или false")
        count = str(len(posts))
        if not verified:
            count = f"{count} подтверждено, перечень уточняется" if posts else "перечень уточняется"
        lines.extend([
            f"## {name}",
            f"Публикации: {count}. {title(platform['status'])}",
            f"Источник: {title(platform['source'])}.",
            f"За неделю · просмотры {metric(platform, 'views')} · досмотры {metric(platform, 'completions')} · подписки {metric(platform, 'followers')}",
        ])
        cohorts: dict[tuple[str, str], list] = {}
        format_counts: dict[str, int] = {}
        seen_ids, seen_urls = set(), set()
        for post in sorted(posts, key=lambda item: timestamp(item["published_at"])):
            published = timestamp(post["published_at"])
            if not start <= published.date() <= end:
                raise ValueError(f"Публикация {post['id']} вне периода")
            if post["id"] in seen_ids or (post["url"] and post["url"] in seen_urls):
                raise ValueError(f"Дубликат публикации {name}: {post['id']}")
            seen_ids.add(post["id"])
            if post["url"]:
                seen_urls.add(post["url"])
            display = post_name(post)
            kind = title(post["format"])
            format_counts[kind] = format_counts.get(kind, 0) + 1
            lines.append(
                f"- {published:%d.%m} · {display} · {kind} · просмотры {metric(post, 'views')}"
                f" · досмотры {metric(post, 'completions')} · подписки {metric(post, 'followers')}"
            )
            first_day = post["views_first_24h"]
            if first_day is not None:
                lines[-1] += f" · за первые 24 ч {metric(post, 'views_first_24h')}"
                if measured is None or measured < published + timedelta(days=1):
                    raise ValueError(f"Нет подтверждённого окна в 24 часа для {post['id']}")
                cohorts.setdefault((kind, title(first_day["label"])), []).append((first_day["value"], post["id"], display))
        for (kind, label), cohort in sorted(cohorts.items()):
            if not verified or len(cohort) < 4 or len(cohort) != format_counts[kind]:
                continue
            ordered = sorted(cohort, key=lambda row: (-row[0], row[1]))
            top = " · ".join(f"{display} ({value})" for value, _, display in ordered[:3])
            worst_value = ordered[-1][0]
            worst = ", ".join(display for value, _, display in ordered if value == worst_value)
            low = f"Провал по просмотрам: {worst} ({worst_value})."
            if ordered[2][0] == worst_value:
                low = "Отдельного провала нет: минимум совпал с результатом в топ-3."
            ranking.extend([f"### {name} · {title(kind)} · {title(label)}", f"Топ-3: {top}", low])
    lines.extend(["## Топ-3 и провал за первые 24 часа"])
    lines.extend(ranking or ["Нужны минимум четыре публикации одной площадки и формата и сопоставимые замеры для всей группы."])
    lines.append("## Три вывода")
    for index, finding in enumerate(findings, 1):
        lines.append(f"{index}. {title(finding) if finding else 'Ожидаются подтверждённые данные.'}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    template = actions.add_parser("template", help="Вывести JSON-шаблон для Claude")
    template.add_argument("--end", type=date.fromisoformat, default=datetime.now(MSK).date() - timedelta(days=1))
    build = actions.add_parser("build", help="Проверить JSON и записать выпуск для Студии")
    build.add_argument("input", type=Path)
    build.add_argument("--stdout", action="store_true", help="Вывести Markdown без записи")
    args = parser.parse_args()
    try:
        if args.action == "template":
            print(json.dumps(make_template(args.end), ensure_ascii=False, indent=2))
            return
        report = json.loads(args.input.read_text(encoding="utf-8"))
        body = render(report)
        if args.stdout:
            print(body, end="")
        else:
            end = date.fromisoformat(report["end"]).isoformat()
            output = KNOWLEDGE / "digest" / "weekly" / f"{end}.md"
            output.parent.mkdir(parents=True, exist_ok=True)
            atomic_text(output, body)
            print(output)
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        parser.exit(2, f"Сводка: {exc}\n")


if __name__ == "__main__":
    main()
