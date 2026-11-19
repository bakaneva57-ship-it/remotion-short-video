"""Очередь Codex: берёт задание из knowledge/queue/*.md и запускает codex exec (architecture/codex-queue-v0.1.md).

  python3 tools/codex_queue.py add <кратко> <файл-с-текстом>   положить задание
  python3 tools/codex_queue.py list                           показать очередь
  python3 tools/codex_queue.py run [--dry]                    выполнить одно (это зовёт служба launchd)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "knowledge/queue"
LOGS = ROOT / "knowledge/sessions/codex-logs"
LOCK = ROOT / "cache/codex-queue.lock"
CODEX = Path.home() / ".antigravity-ide/extensions/openai.chatgpt-26.1111.21308-darwin-arm64/bin/macos-aarch64/codex"
PER_DAY = 20
HEADER = ("Ты Codex на контент-заводе. Прочитай AGENTS.md (там же вкус: knowledge/cd/dasha-vision.md и knowledge/cd/etalons/etalons.md). "
          "Первая строка ответа — «ACK — Codex принял <задание>». Свой балл не ставь. Итог: что сделано, что не вышло, файлы — "
          "в knowledge/sessions/HANDOFF-{date}-CODEX-{name}.md. Chrome у тебя нет: PNG/QA/Критика не запускай, это сделает Claude.\n\nЗадание:\n")


def _meta(text: str) -> dict[str, str]:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l) if m else {}


def _set_status(f: Path, status: str, extra: str = "") -> None:
    s = f.read_text()
    s = re.sub(r"^status:.*$", f"status: {status}", s, count=1, flags=re.M)
    if extra:
        s = s.replace("\n---\n", f"\n{extra}\n---\n", 1)
    f.write_text(s)


def items() -> list[tuple[Path, dict[str, str]]]:
    QUEUE.mkdir(parents=True, exist_ok=True)
    return [(f, {k.strip(): v.strip() for k, v in _meta(f.read_text()).items()}) for f in sorted(QUEUE.glob("[0-9]*.md"))]


def add(name: str, src: str) -> Path:
    n = len(items()) + 1
    slug = re.sub(r"[^\w-]+", "-", name.lower()).strip("-")[:40]
    f = QUEUE / f"{n:03d}-{slug}.md"
    f.write_text(f"---\nfrom: claude\nstatus: new\nadded: {datetime.now():%Y-%m-%d %H:%M}\n---\n{Path(src).read_text()}")
    return f


def _event(kind: str, name: str, data: dict) -> None:
    now = datetime.now().astimezone()
    ev = dict(specversion="factory-1", id=f"ev-{now:%Y%m%d-%H%M%S}-{os.urandom(2).hex()}", type=kind,
              time=now.isoformat(timespec="seconds"), actor="script:codex", workspace="own",
              subject=f"job:codex-{name}", data=dict(step="codex", **data), source="tools/codex_queue.py")
    env = dict(os.environ, FACTORY_ACTOR="codex")
    subprocess.run([str(ROOT / "tools/factory"), "base", "add", "-"], input=json.dumps(ev, ensure_ascii=False), text=True,
                   env=env, capture_output=True)


def run(dry: bool) -> int:
    today = datetime.now().strftime("%Y-%m-%d")
    done_today = sum(1 for _f, m in items() if m.get("started", "").startswith(today))
    todo = [(f, m) for f, m in items() if m.get("status") == "new"]
    if not todo:
        print("очередь пуста"); return 0
    if done_today >= PER_DAY:
        print(f"лимит {PER_DAY} в сутки"); return 0
    if LOCK.exists() and time.time() - LOCK.stat().st_mtime < 3 * 3600:
        print("занято другим заданием"); return 0
    f, _m = todo[0]
    name = f.stem
    body = f.read_text().split("\n---\n", 1)[-1]
    cmd = [str(CODEX), "exec", "-C", str(ROOT), "-s", "workspace-write", HEADER.format(date=today, name=name) + body]
    if dry:
        print("запустил бы:", f.name); return 0
    LOCK.parent.mkdir(exist_ok=True); LOCK.write_text(name)
    _set_status(f, "running", f"started: {datetime.now():%Y-%m-%d %H:%M}")
    _event("job.started", name, {"file": str(f.relative_to(ROOT))})
    LOGS.mkdir(parents=True, exist_ok=True)
    log = LOGS / f"queue-{name}.log"
    t0 = time.time()
    try:
        with log.open("w") as out:
            code = subprocess.run(cmd, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=3 * 3600).returncode
    except subprocess.TimeoutExpired:
        code = -1
    finally:
        LOCK.unlink(missing_ok=True)
    ok = code == 0
    _set_status(f, "done" if ok else "failed", f"exit: {code}")
    _event("job.finished" if ok else "job.failed", name, {"seconds": round(time.time() - t0), "log": str(log.relative_to(ROOT)),
                                                         **({} if ok else {"error": f"exit {code}"})})
    print(f.name, "→", "done" if ok else f"failed ({code})")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["add"] and len(a) == 3:
        print(add(a[1], a[2]))
    elif a[:1] == ["list"]:
        for f, m in items():
            print(m.get("status", "?"), f.name)
    elif a[:1] == ["run"]:
        sys.exit(run("--dry" in a))
    else:
        print(__doc__)
