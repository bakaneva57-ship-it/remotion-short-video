"""Проверить лимит и простой фоновой очереди Claude, записать статус и уведомить."""
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from factory.storage import append_line, atomic_text, file_lock

LOG_DIR = Path.home() / "Library/Logs/content-factory"
IDLE_SECONDS = 20 * 60
REPEAT_SECONDS = 3 * 60 * 60


def live_markers(directory: Path):
    for marker in directory.glob("*"):
        try:
            pid = int(marker.read_text())
            if pid <= 0 or marker.suffix != f".{pid}":
                continue
            try:
                os.kill(pid, 0)
            except PermissionError:
                pass
            yield marker.stat().st_mtime
        except (FileNotFoundError, ProcessLookupError, ValueError, IsADirectoryError):
            continue


def limit_reason(flag: Path, now: float) -> str:
    try:
        reset = int(flag.read_text())
        if reset > now:
            return f"Лимит Claude до {datetime.fromtimestamp(reset):%H:%M (%d.%m)}"
        return ""
    except FileNotFoundError:
        return ""
    except (ValueError, OverflowError, OSError):
        return "Стоит флаг лимита Claude, время сброса неизвестно"


def check(root: Path, state_path: Path, now: float) -> None:
    with file_lock(state_path):
        try:
            state = json.loads(state_path.read_text())
        except (FileNotFoundError, ValueError):
            state = {}
        claude = root / ".claude"
        slots = claude / "job-slots"
        active = next(live_markers(slots), None) is not None
        oldest = min(
            (*live_markers(claude / "job-slots.pending"), *live_markers(claude / "job-slots.wait")),
            default=None,
        )
        if active:
            state["last_active"] = now
        reason = limit_reason(claude / "limit-until", now)
        kind = "limit"
        if not reason and not active and oldest is not None:
            try:
                last_slot_change = slots.stat().st_mtime
            except FileNotFoundError:
                last_slot_change = 0
            if now - max(oldest, last_slot_change, state.get("last_active", 0)) > IDLE_SECONDS:
                kind, reason = "idle", "Очередь Claude застряла, более 20 мин ни одна задача не идёт"
        if not reason or now - state.get(kind, float("-inf")) < REPEAT_SECONDS:
            if active:
                atomic_text(state_path, json.dumps(state))
            return

        action = "Продолжаем через Codex (код, исследования, тексты) и чаты приложения (монтаж)."
        message = f"{reason}. {action}"
        stamp = datetime.fromtimestamp(now).strftime("%d.%m %H:%M")
        append_line(root / "knowledge/queue/STATUS.md", f"\n- Сторож Claude · {stamp} · {message}\n")
        state[kind] = now
        atomic_text(state_path, json.dumps(state))
        title = "🛑 Лимит фонового Claude" if kind == "limit" else "🛑 Очередь Claude застряла"
        subprocess.run([str(root / "tools/notify_phone.sh"), title, message], cwd=root, timeout=60, check=True)


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    check(ROOT, LOG_DIR / "queue-watch-state.json", time.time())


if __name__ == "__main__":
    main()
