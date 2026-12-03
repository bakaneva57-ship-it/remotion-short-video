"""Очередь Codex: берёт задание из knowledge/queue/*.md и запускает codex exec (architecture/codex-queue-v0.1.md).

  python3 tools/codex_queue.py add <кратко> <файл-с-текстом>   положить задание
  python3 tools/codex_queue.py list                           показать очередь
  python3 tools/codex_queue.py run [--dry|--once]             обработать очередь (launchd)
"""
from __future__ import annotations

import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "knowledge/queue"
LOGS = ROOT / "knowledge/sessions/codex-logs"
LOCK = ROOT / "cache/codex-queue.lock"
sys.path.insert(0, str(ROOT / "engine"))
from factory.storage import atomic_text, file_lock

EXTENSIONS = Path.home() / ".antigravity-ide/extensions"

PER_DAY = 200
HEADER = ("Ты Codex на контент-заводе. Прочитай AGENTS.md (там же вкус: knowledge/cd/dasha-vision.md и knowledge/cd/etalons/etalons.md). "
          "Первая строка ответа — «ACK — Codex принял <задание>». Свой балл не ставь. Итог: что сделано, что не вышло, файлы — "
          "в knowledge/sessions/HANDOFF-{date}-CODEX-{name}.md. Chrome у тебя нет: PNG/QA/Критика не запускай, это сделает Claude. "
          "ПРОГРЕСС (25.11): после каждого шага строка в knowledge/queue/progress/codex-{name}.md «ЧЧ:ММ — что сделано — где»; "
          "если файл уже есть — это повтор после обрыва: продолжай с первого незаконченного шага, не переделывай. "
          "Не правь tools/claude_job.sh и другие скрипты, пока они запущены (pgrep -f); если нужно — дождись, пока процессы закончатся.\n\nЗадание:\n")


def _meta(text: str) -> dict[str, str]:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l) if m else {}


def _set_status(f: Path, status: str, extra: str = "") -> None:
    header, separator, body = f.read_text().partition("\n---\n")
    if not separator:
        raise ValueError(f"нет заголовка задания: {f}")
    meta = {key.strip(): value.strip() for key, value in _meta(header + separator).items()}
    meta["status"] = status
    if status == "running":
        for key in ("exit", "finished"):
            meta.pop(key, None)
    for line in extra.splitlines():
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    updated = "\n".join(f"{key}: {value}" for key, value in meta.items())
    atomic_text(f, f"---\n{updated}\n---\n{body}")


def items() -> list[tuple[Path, dict[str, str]]]:
    QUEUE.mkdir(parents=True, exist_ok=True)
    return [(f, {k.strip(): v.strip() for k, v in _meta(f.read_text()).items()}) for f in sorted(QUEUE.glob("[0-9]*.md"))]


def add(name: str, src: str) -> Path:
    QUEUE.mkdir(parents=True, exist_ok=True)
    text = Path(src).read_text()
    with file_lock(QUEUE / "numbering"):
        n = max((int(re.match(r"\d+", f.name)[0]) for f, _ in items()), default=0) + 1
        slug = re.sub(r"[^\w-]+", "-", name.lower()).strip("-")[:40]
        f = QUEUE / f"{n:03d}-{slug}.md"
        atomic_text(f, f"---\nfrom: claude\nstatus: new\nadded: {datetime.now():%Y-%m-%d %H:%M}\n---\n{text}")
    return f


def _event(kind: str, name: str, data: dict) -> None:
    now = datetime.now().astimezone()
    ev = dict(specversion="factory-1", id=f"ev-{now:%Y%m%d-%H%M%S}-{os.urandom(2).hex()}", type=kind,
              time=now.isoformat(timespec="seconds"), actor="script:codex", workspace="own",
              subject=f"job:codex-{name}", data=dict(step="codex", **data), source="tools/codex_queue.py")
    env = dict(os.environ, FACTORY_ACTOR="codex")
    try:
        result = subprocess.run([str(ROOT / "tools/factory"), "base", "add", "-"], input=json.dumps(ev, ensure_ascii=False),
                                text=True, env=env, capture_output=True, timeout=30)
        if result.returncode:
            print(f"База: {result.stderr.strip()}", file=sys.stderr)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"База: {exc}", file=sys.stderr)


def _codex() -> str:
    configured = os.environ.get("FACTORY_CODEX_BIN") or shutil.which("codex")
    if configured:
        return configured
    candidates = [p for p in EXTENSIONS.glob("openai.chatgpt-*/bin/macos-*/codex") if os.access(p, os.X_OK)]
    if not candidates:
        raise FileNotFoundError("codex: задайте FACTORY_CODEX_BIN или добавьте codex в PATH")
    return str(max(candidates, key=lambda p: p.stat().st_mtime))


def run(dry: bool, *, drain: bool = False) -> int:
    if dry:
        return _run(dry)
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    # Старый запущенный экземпляр ещё пользуется меткой до своего завершения.
    try:
        if time.time() - LOCK.stat().st_mtime < 3 * 3600:
            print("занято другим заданием")
            return 0
    except FileNotFoundError:
        pass
    guard = LOCK.with_name("codex-run")
    try:
        with file_lock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB):
            return _run(dry, drain=drain)
    except BlockingIOError:
        print("занято другим заданием")
        return 0


def _run(dry: bool, *, drain: bool = False) -> int:
    if not dry:
        for path, meta in items():
            if meta.get("status") == "running":
                # Повтор прерванного задания может дублировать уже сделанную работу.
                _set_status(path, "failed", "exit: interrupted")
    fails = 0
    while True:
        try:
            code = _run_one(dry)
        except FileNotFoundError as exc:
            print(f"codex: {exc}", file=sys.stderr)
            return 127
        if code is None:
            return 0
        if dry or not drain:
            return 0
        # 25.11: одна упавшая задача (дайджесты 21–24.11) держала всю очередь — теперь идём дальше;
        # стоп только если нет codex (127) или две ошибки подряд (обычно лимит — codex-revive вернёт их сам)
        fails = fails + 1 if code else 0
        if code == 127 or fails >= 2:
            print("пакет остановлен: две ошибки подряд или нет codex; остальные задания остались в очереди", flush=True)
            return 127 if code == 127 else 1
        if code:
            print("задание упало, беру следующее", flush=True)


def _run_one(dry: bool) -> int | None:
    today = datetime.now().strftime("%Y-%m-%d")
    jobs = items()
    done_today = sum(1 for _, meta in jobs if meta.get("started", "").startswith(today))
    todo = [(path, meta) for path, meta in jobs if meta.get("status") == "new"]
    if not todo:
        print("очередь пуста")
        return None
    if done_today >= PER_DAY:
        print(f"лимит {PER_DAY} в сутки")
        return None
    f, _m = todo[0]
    name = f.stem
    body = f.read_text().split("\n---\n", 1)[-1]
    if dry:
        print("запустил бы:", f.name); return 0
    executable = _codex()
    cmd = [executable, "exec", "-C", str(ROOT), "-s", "workspace-write", HEADER.format(date=today, name=name) + body]
    LOGS.mkdir(parents=True, exist_ok=True)
    _set_status(f, "running", f"started: {datetime.now():%Y-%m-%d %H:%M}")
    _event("job.started", name, {"file": str(f.relative_to(ROOT))})
    log = LOGS / f"queue-{name}.log"
    t0 = time.time()
    try:
        with log.open("a", encoding="utf-8") as out:
            out.write(f"\n--- запуск {datetime.now().isoformat(timespec='seconds')} ---\n")
            out.flush()
            code = subprocess.run(cmd, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=3 * 3600).returncode
    except subprocess.TimeoutExpired:
        code = -1
    except OSError as exc:
        print(f"codex: {exc}", file=sys.stderr)
        code = 127
    ok = code == 0
    _set_status(f, "done" if ok else "failed", f"exit: {code}")
    _event("job.finished" if ok else "job.failed", name, {"seconds": round(time.time() - t0), "log": str(log.relative_to(ROOT)),
                                                         **({} if ok else {"error": f"exit {code}"})})
    print(f.name, "→", "done" if ok else f"failed ({code})", flush=True)
    return code


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["add"] and len(a) == 3:
        print(add(a[1], a[2]))
    elif a[:1] == ["list"]:
        for f, m in items():
            print(m.get("status", "?"), f.name)
    elif a[:1] == ["run"]:
        sys.exit(run("--dry" in a, drain="--once" not in a))
    else:
        print(__doc__)
