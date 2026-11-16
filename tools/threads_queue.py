"""Публикатор очереди Threads: в окно режима выкладывает следующий одобренный пост из knowledge/threads.json (страница Студии «Threads»).

Запуск службой раз в 10 мин (~/Library/LaunchAgents/local.content-factory.threads.plist) или руками: python3 tools/threads_queue.py [--dry]
Режим (её «да» 16.11): дни 1–3 — 1 пост/день, с 4-го — 2, с 15-го — 3; окна по МСК из regime.windows_msk (каждое — 90 мин).
Только статус approved; черновики ждут её «одобрить». Ключ продлевается сам, если ему ≥ 30 дней (живёт 60).
"""
import argparse
import json
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
DATA = HOME / "knowledge/threads.json"
ENV = Path.home() / ".config/content-factory/threads.env"
MSK = timezone(timedelta(hours=3))
WINDOW = timedelta(minutes=90)


def refresh_token() -> None:
    env = dict(l.split("=", 1) for l in ENV.read_text().splitlines() if "=" in l)
    born = datetime.fromisoformat(env.get("THREADS_TOKEN_DATE", "2026-11-16"))
    if datetime.now() - born < timedelta(days=30):
        return
    q = urllib.parse.urlencode({"grant_type": "th_refresh_token", "access_token": env["THREADS_TOKEN"]})
    with urllib.request.urlopen(f"https://graph.threads.net/refresh_access_token?{q}", timeout=60) as r:
        new = json.load(r)["access_token"]
    ENV.write_text(f"THREADS_TOKEN={new}\nTHREADS_TOKEN_DATE={datetime.now().date().isoformat()}\n")
    print("ключ Threads продлён на 60 дней")


def remind() -> None:
    """Её страх 16.11: «без моих напоминаний… я могу забыть» — карточка «ждёт тебя» в «Плане», пока очередь пуста."""
    pf = HOME / "knowledge/plan.json"
    plan = json.loads(pf.read_text())
    t = next((x for x in plan["tasks"] if x["id"] == "t-threads-approve"), None)
    if t and t.get("status") == "wait":
        return
    if not t:
        t = {"id": "t-threads-approve", "title": "Threads: одобрить посты — очередь пуста, публикация стоит", "board": "key", "stage": "Д",
             "done_when": "в очереди ≥ 3 одобренных поста", "quote": "просто без моих напоминаний я боюсь ты не будешь выкладывать а я могу забыть"}
        plan["tasks"].append(t)
    t.update(status="wait", ask="Открой «Threads» слева и одобри 2–3 черновика — они выйдут сами по режиму.")
    pf.write_text(json.dumps(plan, ensure_ascii=False, indent=2))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry", action="store_true", help="только сказать, что выложил бы")
    a = ap.parse_args()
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
    nxt = next((p for p in d["posts"] if p["status"] == "approved"), None)
    if not nxt:
        remind()
        print("нет одобренных постов — ждут её на странице «Threads» (карточка в «Плане»)")
        return 0
    if a.dry:
        print(f"выложил бы {nxt['id']}: {nxt['text'][:60]}…")
        return 0
    refresh_token()
    cmd = [str(HOME / "engine/remotion/.venv/bin/python"), str(HOME / "tools/threads_post.py"), "--text", nxt["text"], "--publish"]
    if nxt.get("media"):
        cmd.insert(2, nxt["media"])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    print(r.stdout[-400:], r.stderr[-400:])
    url = next((l.split(": ", 1)[1] for l in r.stdout.splitlines() if l.startswith("ОПУБЛИКОВАНО")), None)
    d = json.loads(DATA.read_text())  # перечитать: она могла править на странице, пока шла публикация
    post = next(p for p in d["posts"] if p["id"] == nxt["id"])
    if url:
        post.update(status="published", url=url, published_at=datetime.now(MSK).isoformat(timespec="minutes"), window=f"{now.date()} {win:%H:%M}")
    else:
        post["error"] = (r.stdout + r.stderr)[-300:]
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    return 0 if url else 1


if __name__ == "__main__":
    sys.exit(main())
