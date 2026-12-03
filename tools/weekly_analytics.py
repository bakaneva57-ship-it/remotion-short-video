"""Недельная аналитика по всем сетям (IG, TikTok, YouTube, FB, LinkedIn, ВК, Threads).

Команды:
  python3 tools/weekly_analytics.py template [--end YYYY-MM-DD]
      Выводит JSON-шаблон для заполнения данными из Metricool MCP.
  python3 tools/weekly_analytics.py build <файл.json>
      Проверяет JSON и записывает выпуск в knowledge/analytics/<end>.json.
  python3 tools/weekly_analytics.py build <файл.json> --stdout
      Проверяет JSON и выводит Markdown без записи.

Воскресный ритуал (Claude):
  1. python3 tools/weekly_analytics.py template --end <воскресенье>
  2. Заполнить шаблон данными из Metricool MCP (mcp__metricool__getAnalyticsDataByMetrics).
  3. python3 tools/weekly_analytics.py build /tmp/analytics_<end>.json
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from factory.paths import KNOWLEDGE
from factory.storage import atomic_text

BRAND_ID = 8241890
UTC7 = timezone(timedelta(hours=7))  # Asia/Saigon (бренд Metricool)

NETWORKS = ["instagram", "tiktok", "youtube", "facebook", "linkedin", "vk", "threads"]

NETWORK_META: dict[str, dict] = {
    "instagram": {"name": "Instagram Reels", "source": "Metricool MCP (connector: reels)", "metric": "views", "action": "interactions (likes+comments+saves+shares)"},
    "tiktok":    {"name": "TikTok",           "source": "Metricool MCP (connector: posts)", "metric": "views", "action": "likes"},
    "youtube":   {"name": "YouTube",           "source": "Metricool MCP (connector: videos published in range)", "metric": "views", "action": "likes"},
    "facebook":  {"name": "Facebook Reels",    "source": "Metricool MCP (connector: reels)", "metric": "videoViews", "action": "actions"},
    "linkedin":  {"name": "LinkedIn",          "source": "Metricool MCP (connector: posts)", "metric": "impressions", "action": "clicks"},
    "vk":        {"name": "ВКонтакте",         "source": "Postmypost (нет API аналитики)", "metric": "views", "action": "likes"},
    "threads":   {"name": "Threads",           "source": "Локальный журнал threads.json", "metric": "просмотры недоступны", "action": "недоступно"},
}


def make_template(end: date) -> dict:
    start = end - timedelta(days=6)
    networks = {}
    for key in NETWORKS:
        m = NETWORK_META[key]
        networks[key] = {
            "name": m["name"],
            "source": m["source"],
            "posts": None,
            "views": None,
            "interactions": None,
            "note": f"Метрика охвата: {m['metric']}. Целевые действия: {m['action']}.",
            "top3": [],
        }
    return {
        "brand_id": BRAND_ID,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "measured_at": None,
        "networks": networks,
    }


def _int_or_none(v) -> int | None:
    if v is None:
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def validate(report: dict) -> str:
    start_d = date.fromisoformat(report["start"])
    end_d = date.fromisoformat(report["end"])
    if (end_d - start_d).days != 6:
        raise ValueError("Нужно ровно 7 дней (start + 6 = end)")
    if report.get("brand_id") != BRAND_ID:
        raise ValueError(f"brand_id должен быть {BRAND_ID}")
    nets = report.get("networks", {})
    missing = set(NETWORKS) - set(nets)
    if missing:
        raise ValueError(f"Нет сетей: {', '.join(sorted(missing))}")
    for key, net in nets.items():
        if key not in NETWORKS:
            raise ValueError(f"Неизвестная сеть: {key}")
        for field in ("name", "source", "top3"):
            if field not in net:
                raise ValueError(f"{key}: нет поля {field}")
        top3 = net["top3"]
        if len(top3) > 3:
            raise ValueError(f"{key}: top3 должен содержать не более 3 записей")
        for i, item in enumerate(top3):
            for f in ("title", "url"):
                if not isinstance(item.get(f), str):
                    raise ValueError(f"{key}.top3[{i}]: поле {f} должно быть строкой")
    return _render(report)


def _render(report: dict) -> str:
    start_d = date.fromisoformat(report["start"])
    end_d = date.fromisoformat(report["end"])
    measured = report.get("measured_at")
    measured_str = measured[:16].replace("T", " ") if measured else "не указан"

    lines = [
        f"# Аналитика {start_d:%d.%m.%Y} — {end_d:%d.%m.%Y}",
        f"Замер: {measured_str}",
        "",
    ]

    total_views = 0
    rows = []
    for key in NETWORKS:
        net = report["networks"].get(key, {})
        v = _int_or_none(net.get("views"))
        intr = _int_or_none(net.get("interactions"))
        posts = _int_or_none(net.get("posts"))
        if v:
            total_views += v
        name = net.get("name", key)
        v_str = f"{v:,}".replace(",", " ") if v is not None else "—"
        i_str = f"{intr:,}".replace(",", " ") if intr is not None else "—"
        p_str = str(posts) if posts is not None else "—"
        rows.append(f"| {name} | {p_str} | {v_str} | {i_str} |")
        lines.append(f"## {name}")
        lines.append(f"Источник: {net.get('source', '—')}. Публикаций: {p_str}. Охват/просмотры: {v_str}. Целевые действия: {i_str}.")
        for item in net.get("top3", []):
            t = item.get("title") or "(без текста)"
            u = item.get("url", "")
            iv = _int_or_none(item.get("views"))
            ii = _int_or_none(item.get("interactions"))
            iv_s = f"{iv:,}".replace(",", " ") if iv is not None else "—"
            ii_s = f"{ii:,}".replace(",", " ") if ii is not None else "—"
            link = f"[{t[:70]}]({u})" if u else t[:70]
            lines.append(f"  • {link} — просм. {iv_s}, действий {ii_s}")
        lines.append("")

    total_str = f"{total_views:,}".replace(",", " ") if total_views else "—"
    lines.insert(2, f"Итого охват/просмотры: {total_str}")
    lines.insert(3, "")
    lines.insert(4, "| Сеть | Публикаций | Охват/просмотры | Целевые действия |")
    lines.insert(5, "|------|-----------|----------------|-----------------|")
    for i, row in enumerate(rows):
        lines.insert(6 + i, row)
    lines.insert(6 + len(rows), "")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="action", required=True)

    t = sub.add_parser("template", help="Вывести JSON-шаблон для Claude")
    t.add_argument("--end", type=date.fromisoformat,
                   default=datetime.now(UTC7).date() - timedelta(days=1),
                   help="Дата воскресенья (конец недели), по умолчанию вчера")

    b = sub.add_parser("build", help="Проверить JSON и записать выпуск")
    b.add_argument("input", type=Path)
    b.add_argument("--stdout", action="store_true", help="Вывести Markdown без записи")

    args = parser.parse_args()
    try:
        if args.action == "template":
            print(json.dumps(make_template(args.end), ensure_ascii=False, indent=2))
            return

        report = json.loads(args.input.read_text(encoding="utf-8"))
        body = validate(report)
        if args.stdout:
            print(body, end="")
        else:
            end = date.fromisoformat(report["end"]).isoformat()
            out = KNOWLEDGE / "analytics" / f"{end}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            atomic_text(out, json.dumps(report, ensure_ascii=False, indent=2))
            print(out)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, f"weekly_analytics: {exc}\n")


if __name__ == "__main__":
    main()
