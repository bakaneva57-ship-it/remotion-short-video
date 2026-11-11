#!/usr/bin/env python3
"""Выжимка дня для ночного итога (0 токенов): коммиты, события Базы, открытые карточки доски → печать в stdout."""
import json, subprocess, sys
from datetime import date, timedelta
from pathlib import Path
H = Path(__file__).resolve().parents[2]
day = sys.argv[1] if len(sys.argv) > 1 else (date.today() - timedelta(days=1)).isoformat()  # в 00:00 подводим вчера
nxt = (date.fromisoformat(day) + timedelta(days=1)).isoformat()
print(f"# День {day}\n\n## Коммиты")
print(subprocess.run(["git", "log", f"--since={day}T00:00", f"--until={nxt}T00:00", "--format=- %s"], cwd=H, capture_output=True, text=True).stdout or "- нет")
print("## События Базы (кратко)")
seen = 0
for f in sorted((H / "base/events").glob("*.jsonl")):
    for l in f.read_text(encoding="utf-8").splitlines():
        e = json.loads(l)
        if not e["time"].startswith(day) or e["type"] in ("frame.embedded", "index.updated"):
            continue
        dd = e["data"]
        txt = dd.get("quote") or dd.get("text") or dd.get("version") or dd.get("mark") or ""
        print(f"- {e['time'][11:16]} {e['type']} {e['subject']} {str(txt)[:120]}")
        seen += 1
        if seen > 150:
            break
print("\n## Открытые карточки доски (id | колонка | статус | заголовок | готово, когда)")
plan = json.loads((H / "knowledge/plan.json").read_text(encoding="utf-8"))
for t in plan["tasks"]:
    if t["status"] not in ("done", "dropped"):
        print(f"- {t['id']} | {t.get('board')} | {t['status']} | {t['title']} | {t.get('done_when', '')}{' | internal' if t.get('internal') else ''}")
print("\n## Запись дня сейчас")
print(json.dumps(next((d for d in plan["days"] if d["date"] == day), None), ensure_ascii=False))
