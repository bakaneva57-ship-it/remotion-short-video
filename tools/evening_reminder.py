"""Напоминание ей в 22:00: её несделанные дела (plan.json → her_todo + карточки со статусом wait) — уведомлением Mac и в knowledge/me/reminders.log."""
import json, pathlib, subprocess, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "knowledge/plan.json").read_text())
items = [t["text"] for t in d.get("her_todo", []) if not t.get("done")]
items += [t["title"] for t in d["tasks"] if t.get("status") == "wait"][:5]
if items:
    body = " • ".join(items[:6])
    subprocess.run(["osascript", "-e", f'display notification "{body.replace(chr(34), chr(39))}" with title "Завод: за тобой сегодня ({len(items)})" sound name "Glass"'])
    with (ROOT / "knowledge/me/reminders.log").open("a") as f:
        f.write(f"\n## {datetime.datetime.now():%d.%m %H:%M}\n" + "\n".join("- " + i for i in items) + "\n")
print("\n".join(items) or "за ней ничего")
