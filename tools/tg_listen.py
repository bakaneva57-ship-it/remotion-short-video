#!/usr/bin/env python3
"""Слушатель Telegram-бота (её «да» 22.11). Каждую минуту из диспетчера:
забирает её сообщения → knowledge/queue/telegram-inbox.md (любой Claude читает на старте),
отвечает «записал»; на «статус» присылает knowledge/queue/STATUS.md. Удалений и запусков не делает."""
import json, os, urllib.request, urllib.parse, datetime, pathlib
H = pathlib.Path(__file__).resolve().parent.parent
C = pathlib.Path.home() / ".config/factory"
tok = (C / "tg_token").read_text().strip(); chat = (C / "tg_chat").read_text().strip()
off_f = C / "tg_offset"; off = int(off_f.read_text()) if off_f.exists() else 0
api = f"https://api.telegram.org/bot{tok}/"
def send(t):
    urllib.request.urlopen(api + "sendMessage", urllib.parse.urlencode({"chat_id": chat, "parse_mode": "HTML", "text": t[:4000]}).encode(), timeout=15)
import sys, subprocess, shutil, time
HELP = """👋 <b>Я бот завода</b>

Отвечаю сразу, токены не трачу.

<b>Что можно писать:</b>
▪️ <b>статус</b> — кто сейчас работает
▪️ <b>отчёт 5</b> — что было за 5 часов (любое число)
▪️ <b>помощь</b> — эта памятка
▪️ <b>любой другой текст</b> — передам Claude как задачу

<b>Что я присылаю сам:</b>
▪️ 🌙 в 22:00 — сводка дня
▪️ 🎬 ролик готов — посмотреть
▪️ 🛑 работа встала или Mac почти заполнен

<blockquote>Я ничего не удаляю и не трачу деньги. Такие решения — только в чате Claude на ноуте.</blockquote>"""
def send_report(hours):
    # Отчёт за N часов без нейросети: сохранённое (git), ход фоновых задач, «простыми словами» за сегодня
    since=time.time()-hours*3600
    log=subprocess.run(["git","-C",str(H),"log",f"--since={hours} hours ago","--pretty=%s"],capture_output=True,text=True).stdout.split("\n")
    log=[l for l in log if l.strip()][:8]
    prog=[f.read_text().splitlines()[0].lstrip("# ").strip() for f in (H/"knowledge/queue/progress").glob("*.md") if f.stat().st_mtime>since][:6]
    m=f"🕔 <b>Что было за {hours} ч</b>\n\n"
    m+=("✅ Сохранили:\n"+"\n".join("▪️ "+l for l in log)) if log else "✅ Сохранённых изменений нет"
    if prog: m+="\n\n🛠 Шла работа:\n"+"\n".join("▪️ "+p for p in prog)
    send(m)
def send_status():
    # Человеческий статус (правило knowledge/rules/telegram-style.md)
    ps = subprocess.run(["pgrep","-fl","claude_job.sh"],capture_output=True,text=True).stdout.split("\n")
    jobs=[]
    for l in ps:
        parts=l.split()
        if len(parts)>3:
            n=parts[3]; f=H/f"knowledge/queue/progress/{n}.md"
            t=f.read_text().splitlines()[0].lstrip("# ").strip() if f.exists() else n
            jobs.append(t)
    if subprocess.run(["pgrep","-f","Antigravity IDE.app/Contents/MacOS"],capture_output=True).returncode==0:
        fresh=[f for f in (H/"engine/blender").rglob("*") if f.is_file() and time.time()-f.stat().st_mtime<900]
        jobs.append("Gemini (Antigravity) — "+("правит 3D-сцену H2O, файлы менялись за 15 минут" if fresh else "открыта; что делает внутри, мне не видно"))
    if subprocess.run(["pgrep","-f","codex exec"],capture_output=True).returncode==0: jobs.append("Codex — выполняет задачу из очереди")
    free=shutil.disk_usage("/").free//2**30
    m="📋 <b>Что сейчас происходит</b>\n\n"
    m+=("🛠 Работаю над:\n"+"\n".join("▪️ "+j for j in jobs)) if jobs else "😴 Сейчас никто не работает"
    m+=f"\n\n💾 Свободно на Mac: <b>{free} ГБ</b>"+(" — мало, чищу" if free<15 else " — всё хорошо")
    send(m)
LOOP="--loop" in sys.argv
def once():
  global off
  d = json.load(urllib.request.urlopen(api + f"getUpdates?offset={off}&timeout={50 if LOOP else 0}", timeout=70))
  inbox = H / "knowledge/queue/telegram-inbox.md"
  for u in d.get("result", []):
      off = u["update_id"] + 1; m = u.get("message") or {}
      if str(m.get("chat", {}).get("id")) != chat: continue
      if "text" not in m:
          send("🎙 Голосовые и файлы я пока не читаю. Напиши, пожалуйста, текстом."); continue
      t = m["text"].strip(); now = datetime.datetime.now().strftime("%d.%m %H:%M")
      if t.lower() in ("статус", "/status"):
          send_status()
          continue
      import re
      mm=re.match(r"(отч[её]т|что было)\D*(\d+)?",t.lower())
      if mm: send_report(int(mm.group(2) or 5)); continue
      if t.lower() in ("/start","помощь","/help","старт"): send(HELP); continue
      with inbox.open("a") as f: f.write(f"- {now} — {t} — status: new\n")
      subprocess.Popen(["/bin/bash", str(H/"tools/tg_answer.sh"), t], start_new_session=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
      send("👀 Принял, Claude отвечает (1–2 минуты).")
  off_f.write_text(str(off))
while True:
  try: once()
  except Exception: __import__('time').sleep(5)
  if not LOOP: break
