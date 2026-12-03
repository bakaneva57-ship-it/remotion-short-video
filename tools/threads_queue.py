"""Публикатор очереди Threads: в каждое окно отправляет один готовый пост.

Запуск службой раз в 10 мин (~/Library/LaunchAgents/local.content-factory.threads.plist) или руками: python3 tools/threads_queue.py [--dry]
Режим и окна по МСК берутся из regime в knowledge/threads.json.
С 20.11 редакционно готовые черновики можно выпускать без отдельного согласования. Отклонённые посты исключены.
"""
import argparse
import fcntl
import json
import subprocess
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "engine"))
from factory.storage import atomic_text, file_lock
from threads_post import pause_message, read_api

DATA = HOME / "knowledge/threads.json"
ENV = Path.home() / ".config/content-factory/threads.env"
MSK = timezone(timedelta(hours=3))
WINDOW = timedelta(minutes=90)


def refresh_token() -> None:
    if paused := pause_message():
        sys.exit(paused)
    env = dict(l.split("=", 1) for l in ENV.read_text().splitlines() if "=" in l)
    born = datetime.fromisoformat(env.get("THREADS_TOKEN_DATE", "2026-11-16"))
    if datetime.now() - born < timedelta(days=30):
        return
    q = urllib.parse.urlencode({"grant_type": "th_refresh_token", "access_token": env["THREADS_TOKEN"]})
    new = read_api(f"https://graph.threads.net/refresh_access_token?{q}")["access_token"]
    ENV.write_text(f"THREADS_TOKEN={new}\nTHREADS_TOKEN_DATE={datetime.now().date().isoformat()}\n")
    print("ключ Threads продлён на 60 дней")


def remind() -> None:
    """Пустая очередь — задача редактору подготовить следующую партию."""
    pf = HOME / "knowledge/plan.json"
    with file_lock(pf):
        plan = json.loads(pf.read_text())
        task = next((x for x in plan["tasks"] if x["id"] == "t-threads-approve"), None)
        if not task:
            task = {"id": "t-threads-approve", "board": "key", "stage": "Д"}
            plan["tasks"].append(task)
        updates = dict(title="Threads: пополнить очередь готовых текстов", status="todo",
                       done_when="в очереди ≥ 3 готовых текста с источниками")
        if all(task.get(key) == value for key, value in updates.items()):
            return
        task.update(updates)
        task.pop("ask", None)
        atomic_text(pf, json.dumps(plan, ensure_ascii=False, indent=2) + "\n")


def ready(post: dict) -> bool:
    text = post.get("text", "")
    return (post["status"] == "approved" or (
        post["status"] == "draft" and post.get("editorial_ready") is True and bool(post.get("source"))
    )) and bool(text.strip()) and len(text) <= 500 and not any(ch in text for ch in "—–")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry", action="store_true", help="только сказать, что выложил бы")
    args = ap.parse_args()
    try:
        with file_lock(DATA.with_name("threads-publisher"), fcntl.LOCK_EX | fcntl.LOCK_NB):
            return publish_next(args.dry)
    except BlockingIOError:
        print("публикатор уже работает")
        return 0


def publish_next(dry: bool) -> int:
    # 25.11: аккаунт Threads отключён, она подала апелляцию — пока есть флаг, не публикуем
    if paused := pause_message():
        print(paused)
        return 0
    d = json.loads(DATA.read_text())
    rg = d["regime"]
    now = datetime.now(MSK)
    day = (now.date() - datetime.fromisoformat(rg["start"]).date()).days + 1  # день режима, с 1
    limit = [n for d0, n in rg["per_day_by_day"] if day >= d0][-1]  # её правка 16.11: «с 4-ого дня по 2 поста в день»
    today = [p for p in d["posts"] if p["status"] == "published" and p.get("published_at", "")[:10] == now.date().isoformat()]
    if len(today) >= limit:
        print(f"сегодня уже {len(today)} из {limit}")
        return 0
    windows = [now.replace(hour=int(w[:2]), minute=int(w[3:]), second=0, microsecond=0) for w in rg["windows_msk"]]
    win = next((w for w in windows if w <= now < w + WINDOW), None)
    if not win:
        print("сейчас не окно публикации")
        return 0
    if any(p.get("window") == f"{now.date()} {win:%H:%M}" for p in today):
        print("в это окно уже выложено")
        return 0
    nxt = next((p for p in d["posts"] if ready(p)), None)
    if not nxt:
        remind()
        print("очередь пуста: нужна новая партия от редактора")
        return 0
    if dry:
        print(f"выложил бы {nxt['id']}")
        return 0
    refresh_token()
    cmd = [str(HOME / "engine/remotion/.venv/bin/python"), str(HOME / "tools/threads_post.py"), "--text", nxt["text"], "--publish"]
    if nxt.get("media"):
        cmd.insert(2, nxt["media"])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    print(r.stdout[-400:], r.stderr[-400:])
    url = next((l.split(": ", 1)[1] for l in r.stdout.splitlines() if l.startswith("ОПУБЛИКОВАНО")), None)
    with file_lock(DATA):
        d = json.loads(DATA.read_text())
        post = next(p for p in d["posts"] if p["id"] == nxt["id"])
        if url is not None:
            post.update(status="published", text=nxt["text"], url=url,
                        published_at=datetime.now(MSK).isoformat(timespec="minutes"),
                        window=f"{now.date()} {win:%H:%M}")
            post.pop("error", None)
        else:
            post["error"] = (r.stdout + r.stderr)[-300:]
        atomic_text(DATA, json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    return 0 if url is not None else 1


if __name__ == "__main__":
    sys.exit(main())
