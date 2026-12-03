"""Проверяет кол-во готовых постов Threads. Если < 3 — уведомляет и ставит задачу.

Запускается диспетчером каждые 360 мин (tools/schedule.json).
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "engine"))
from factory.storage import atomic_text, file_lock

DATA = HOME / "knowledge/threads.json"
NOTIFY = HOME / "tools/notify_phone.sh"
PLAN = HOME / "knowledge/plan.json"
LIMIT_QUEUE = HOME / "knowledge/queue/limit/threads-посты.md"
THRESHOLD = 3


def ready(post: dict) -> bool:
    text = post.get("text", "")
    return (post["status"] == "approved" or (
        post["status"] == "draft"
        and post.get("editorial_ready") is True
        and bool(post.get("source"))
    )) and bool(text.strip()) and len(text) <= 500 and not any(ch in text for ch in "—–")


def main() -> None:
    d = json.loads(DATA.read_text())
    count = sum(1 for p in d["posts"] if ready(p))
    print(f"Threads: готовых постов в очереди: {count}")
    if count >= THRESHOLD:
        return

    msg = f"Threads: в очереди {count} из {THRESHOLD}"
    detail = "Нужны новые посты — knowledge/queue/limit/threads-посты.md"
    subprocess.run([str(NOTIFY), msg, detail], timeout=30)

    # Задача на доске
    with file_lock(PLAN):
        plan = json.loads(PLAN.read_text())
        task = next((x for x in plan["tasks"] if x["id"] == "t-threads-approve"), None)
        if not task:
            task = {"id": "t-threads-approve", "board": "key", "stage": "Д"}
            plan["tasks"].append(task)
        updates = dict(
            title=f"Threads: в очереди {count} поста(ов), нужно добавить до {THRESHOLD}+",
            status="todo",
            done_when=f"в очереди >= {THRESHOLD} готовых текстов",
        )
        if not all(task.get(k) == v for k, v in updates.items()):
            task.update(updates)
            task.pop("ask", None)
            atomic_text(PLAN, json.dumps(plan, ensure_ascii=False, indent=2) + "\n")

    # Лимит-файл для следующего чата Claude
    if not LIMIT_QUEUE.exists() or "status: open" not in LIMIT_QUEUE.read_text():
        LIMIT_QUEUE.write_text(
            f"status: open\nпричина: threads_low_check.py зафиксировал {count} готовых постов ({date.today()})\n\n"
            "## Задача\n"
            "Очередь Threads почти пуста. Напиши 9 постов на следующие 3 дня по правилам из threads.json и "
            "knowledge/research/2026-11-16-threads-прогрев-и-ведение.md: правка её речи из корпуса, "
            "каждый через навык humanizer, без длинных тире. Темы: контент-завод, кейс, жизнь. "
            "Положи со status approved в threads.json, проверь tools/threads_queue.py --dry. "
            "Прогресс пиши в knowledge/queue/progress/threads-посты.md.\n\n"
            "## Что уже сделано (из knowledge/queue/progress/threads-посты.md)\n"
            "(записей нет)\n",
            encoding="utf-8",
        )
        print(f"Лимит-файл создан: {LIMIT_QUEUE}")


if __name__ == "__main__":
    main()
