#!/usr/bin/env python3
"""Единый форматировщик и отправщик TG-сообщений завода (23.11).
Все отправители должны использовать send_tg() или format_evening() из этого модуля.
Правила: knowledge/rules/telegram-style.md"""
import datetime
import json
import pathlib
import re
import subprocess
import urllib.parse
import urllib.request

H = pathlib.Path(__file__).resolve().parent.parent
_CFG = pathlib.Path.home() / ".config/factory"


def _tg_creds() -> tuple[str, str]:
    return (_CFG / "tg_token").read_text().strip(), (_CFG / "tg_chat").read_text().strip()


def send_tg(text: str) -> None:
    """Отправить HTML-текст напрямую в Telegram (без notify_phone.sh)."""
    tok, chat = _tg_creds()
    urllib.request.urlopen(
        f"https://api.telegram.org/bot{tok}/sendMessage",
        urllib.parse.urlencode({
            "chat_id": chat,
            "parse_mode": "HTML",
            "text": text[:4000],
            "disable_web_page_preview": "true",
        }).encode(),
        timeout=15,
    )


def _age_days(said: str) -> int:
    """Сколько дней назад. Форматы: 'ДД.ММ', 'ГГГГ-ММ-ДД'."""
    today = datetime.date.today()
    try:
        if re.match(r"\d{2}\.\d{2}$", said):
            d = datetime.datetime.strptime(f"{said}.{today.year}", "%d.%m.%Y").date()
        elif re.match(r"\d{4}-\d{2}-\d{2}", said):
            d = datetime.date.fromisoformat(said[:10])
        else:
            return 0
        delta = (today - d).days
        return delta if delta >= 0 else delta + 365
    except Exception:
        return 0


def filter_her_todo(plan: dict, max_age_days: int = 3) -> list:
    """Только актуальные пункты «За тобой»: не выполнены, не старше N дней."""
    items = []
    for t in plan.get("her_todo", []):
        if t.get("done"):
            continue
        if _age_days(t.get("said", "")) > max_age_days:
            continue
        items.append(t["text"])
    for t in plan.get("tasks", []):
        if t.get("status") != "wait" or not t.get("ask"):
            continue
        if _age_days(t.get("said", t.get("added", ""))) > max_age_days:
            continue
        items.append(t["ask"])
    return items[:4]


def _bg_jobs() -> list:
    """Список фоновых задач Claude: (описание, ожидаемое время готовности)."""
    jobs = []
    ps = subprocess.run(["pgrep", "-fl", "claude_job.sh"], capture_output=True, text=True).stdout.splitlines()
    for line in ps:
        parts = line.split()
        if len(parts) > 3:
            name = parts[3]
            pf = H / f"knowledge/queue/progress/{name}.md"
            title = pf.read_text().splitlines()[0].lstrip("# ").strip() if pf.exists() else name
            jobs.append((title, "уточняется"))
    return jobs


def format_evening(
    done: list,
    published: list,
    in_progress: list,
    her_todo: list,
    weekend: bool = False,
) -> str:
    """УСТАРЕЛО с 25.11: не использовать для Telegram (данные «вышло» из plan.json врали). Итог дня — только tools/day_report.sh.

    Строит вечерний отчёт по правилам telegram-style.md.

    done       — список строк «что сделали» (человеческий язык)
    published  — список (сеть, кол-во) или (сеть, кол-во, ссылка)
    in_progress— список (описание, готово_к_ЧЧ:ММ)
    her_todo   — список строк «нужно от тебя»
    """
    today = datetime.date.today()
    lines = [f"🌙 <b>Итог дня, {today.strftime('%d.%m')}</b>"]

    # ✅ Сделано
    lines.append("")
    lines.append("✅ <b>Сделано</b>")
    if done:
        for item in done[:6]:
            lines.append(f"▪️ {item}")
    else:
        lines.append("▪️ без крупных новостей")

    # 📤 Вышло по сетям
    lines.append("")
    lines.append("📤 <b>Вышло по сетям</b>")
    if published:
        for p in published:
            if len(p) == 3:
                net, count, url = p
                lines.append(f"▪️ {net}: <b>{count}</b> — {url}")
            else:
                net, count = p
                lines.append(f"▪️ {net}: <b>{count}</b>")
    else:
        lines.append("▪️ сегодня ничего не выложено")

    # ⏳ В работе
    lines.append("")
    lines.append("⏳ <b>В работе</b>")
    if in_progress:
        for desc, ready in in_progress:
            lines.append(f"▪️ {desc} — готово к {ready}")
    else:
        lines.append("▪️ очередь пуста")

    # 🙋 Нужно от тебя
    if not weekend:
        lines.append("")
        lines.append("🙋 <b>Нужно от тебя</b>")
        if her_todo:
            for item in her_todo[:4]:
                lines.append(f"▪️ {item}")
        else:
            lines.append("▪️ ничего")

    return "\n".join(lines)


def format_notify(title: str, body: str) -> str:
    """Простой шаблон для разовых уведомлений (рендер готов, диск заканчивается и т.п.)."""
    now = datetime.datetime.now().strftime("%H:%M")
    lines = [f"{title} <i>{now}</i>"]
    if body:
        lines.append("")
        lines.append(body)
    return "\n".join(lines)
