#!/usr/bin/env python3
"""Диспетчер завода (21.11, её «да»): один LaunchAgent раз в минуту вместо 10+ будильников.
Читает tools/schedule.json, запускает то, чему пора; задачи ai=true — строго по одной
(пока одна работает, остальные ждут). Пишет понятную сводку knowledge/queue/STATUS.md.
  python3 tools/dispatcher.py         — обычный тик
  python3 tools/dispatcher.py --dry   — только показать, что запустил бы (ничего не запускает)
"""
import json, os, subprocess, sys, time
from datetime import datetime
from pathlib import Path

H = os.path.expanduser("~/content-factory")
os.chdir(H)
STATE = ".claude/dispatcher-state.json"
LOG = os.path.expanduser("~/Library/Logs/content-factory/dispatcher.log")
STATUS = Path("knowledge/queue/STATUS.md")
DRY = "--dry" in sys.argv
sys.path.insert(0, os.path.join(H, "engine"))
from factory.storage import atomic_text, file_lock

def load(p, d):
    try:
        return json.load(open(p))
    except Exception:
        return d

def alive(pid):
    try:
        os.kill(pid, 0); return True
    except Exception:
        return False

def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, "a").write(f"{datetime.now():%d.%m %H:%M} {msg}\n")

def due(t, st, now):
    last = st.get("last", 0)
    if "every" in t:
        return now - last >= t["every"] * 60
    for hm in t.get("at", []):
        h, m = map(int, hm.split(":"))
        slot = datetime.now().replace(hour=h, minute=m, second=0, microsecond=0).timestamp()
        if now >= slot and last < slot and now - slot < 6 * 3600:  # пропущенный слот догоняем до 6 ч (сон компьютера)
            return True
    return False

def main():
    sched = load("tools/schedule.json", {"tasks": []})["tasks"]
    now = time.time()
    if not os.path.exists(STATE) and not DRY:  # первый запуск: сегодняшние слоты уже отработали старые будильники
        json.dump({t["name"]: {"last": now, "ai": t.get("ai", False)} for t in sched}, open(STATE, "w"), ensure_ascii=False)
        log("диспетчер включён")
    state = load(STATE, {})
    ai_running = [n for n, s in state.items() if s.get("ai") and s.get("pid") and alive(s["pid"])]
    for t in sched:
        st = state.setdefault(t["name"], {})
        st["ai"] = t.get("ai", False)
        if st.get("pid") and alive(st["pid"]):
            # 27.11: «Редактор Threads» завис на 19 ч и держал очередь — не вышли итог дня, дайджест, правки.
            # Фоновая задача Claude дольше лимита (max_min, по умолчанию 120) — снимаем и пишем ей в Telegram.
            lim = t.get("max_min", 120 if t.get("ai") else 0)
            if lim and now - st.get("last", now) > lim * 60 and not st.get("hung_told"):
                if not load("tools/schedule.json", {}).get("kill_hung"):  # снимать — только после её «да» (27.11)
                    st["hung_told"] = True
                    log(f"зависла «{t['name']}» (дольше {lim} мин), жду её «да» на снятие")
                    continue
                try:
                    os.killpg(os.getpgid(st["pid"]), 15)
                except Exception:
                    pass
                log(f"снял зависшую «{t['name']}» (дольше {lim} мин)")
                # 27.11 её «зачем мне сообщение в тг… тебе нужно себе отправить»: не ей, а в очередь Claude
                open(os.path.join(H, "knowledge/queue/limit", f"dispatcher-hung-{st['pid']}.md"), "w").write(
                    f"status: open\n# «{t['name']}» снята диспетчером {datetime.now():%d.%m %H:%M} (дольше {lim} мин)\n\n## Задача\nРазобрать, почему зависла, и довести её работу: {t['cmd']}\n")
                st.pop("pid", None)
                if t["name"] in ai_running:
                    ai_running.remove(t["name"])
            continue  # ещё работает с прошлого раза (или только что снята)
        st.pop("pid", None)
        if not due(t, st, now):
            continue
        if t.get("ai") and ai_running and not t.get("must"):  # must: обязательные (итог дня) не ждут очередь
            st["waiting"] = f"ждёт: работает «{ai_running[0]}»"
            continue
        if DRY:
            print("запустил бы:", t["name"]); continue
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        p = subprocess.Popen(t["cmd"], shell=True, cwd=H, stdout=open(LOG, "a"), stderr=subprocess.STDOUT, start_new_session=True)
        st.update(pid=p.pid, last=now, started=f"{datetime.now():%d.%m %H:%M}")
        st.pop("waiting", None)
        log(f"старт «{t['name']}» pid {p.pid}")
        if t.get("ai"):
            ai_running.append(t["name"])
    if DRY:
        return
    json.dump(state, open(STATE, "w"), ensure_ascii=False, indent=1)
    # сводка для неё
    rows = ["# Что сейчас работает (обновляет tools/dispatcher.py раз в минуту)", "",
            f"Обновлено: {datetime.now():%d.%m %H:%M}. Расписание: `tools/schedule.json`. Журнал: `~/Library/Logs/content-factory/dispatcher.log`.", "",
            "| Задача | Кто | Когда | Последний запуск | Сейчас |", "|---|---|---|---|---|"]
    for t in sched:
        st = state.get(t["name"], {})
        when = f"каждые {t['every']} мин" if "every" in t else ", ".join(t.get("at", []))
        now_s = "работает" if st.get("pid") and alive(st["pid"]) else st.get("waiting", "—")
        rows.append(f"| {t['name']} | {t.get('who', 'скрипт')} | {when} | {st.get('started', '—')} | {now_s} |")
    with file_lock(STATUS):
        try:
            alerts = [line for line in STATUS.read_text().splitlines() if line.startswith("- Сторож Claude · ")]
        except FileNotFoundError:
            alerts = []
        if alerts:
            rows.extend(["", "## Сторож Claude", "", *alerts])
        atomic_text(STATUS, "\n".join(rows) + "\n")

main()
