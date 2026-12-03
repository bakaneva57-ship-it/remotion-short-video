"""Напоминание ей в 22:00: несделанные дела (plan.json) — уведомлением Mac и в reminders.log.
Вечерняя сводка в Telegram — по правилам tg_format.py (23.11)."""
import json
import pathlib
import subprocess
import datetime
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tg_format

d = json.loads((ROOT / "knowledge/plan.json").read_text())

# Фильтр «За тобой»: только свежие (не старше 3 дней), не выполненные
her_items = tg_format.filter_her_todo(d, max_age_days=3)

# Mac-уведомление (сокращённо)
if her_items:
    body = " • ".join(her_items[:4])
    subprocess.run([
        "osascript", "-e",
        f'display notification "{body.replace(chr(34), chr(39))}" with title "Завод: за тобой ({len(her_items)})" sound name "Glass"',
    ])
    with (ROOT / "knowledge/me/reminders.log").open("a") as f:
        f.write(f"\n## {datetime.datetime.now():%d.%m %H:%M}\n" + "\n".join("- " + i for i in her_items) + "\n")
print("\n".join(her_items) or "за ней ничего")

# Вечерняя сводка в Telegram
today = datetime.date.today()
tom = today + datetime.timedelta(days=1)
weekend = tom.weekday() >= 5

# Что сделали (из day-human.md)
human = ROOT / "knowledge/me/day-human.md"
done = []
if human.exists():
    for l in human.read_text().splitlines():
        if l.startswith("- ") and today.strftime("%d.%m") in l:
            done.append(l[2:].split(" — ", 1)[-1])

# Что сейчас в работе (фоновые задачи)
in_progress = tg_format._bg_jobs()

# Что вышло (пока из plan.json — ключ today_published если есть)
published = []
for day_rec in d.get("days", []):
    if day_rec.get("date") == today.isoformat():
        for p in day_rec.get("published", []):
            published.append((p.get("network", "?"), p.get("count", 0)))

msg = tg_format.format_evening(
    done=done,
    published=published,
    in_progress=in_progress,
    her_todo=her_items,
    weekend=weekend,
)

# 25.11: в Telegram этот шаблон больше НЕ шлём (её «опять у нас же есть правила…»):
# итог дня только tools/day_report.sh — по сетям, «вышло N», названия ссылками, без «не вышло»/«завтра».
# Здесь остаётся только напоминание на Mac (выше по файлу).
