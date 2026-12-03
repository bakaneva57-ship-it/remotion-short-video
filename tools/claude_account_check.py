"""Вывести аккаунт фонового Claude и записать расхождение с ожидаемым в STATUS."""
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from factory.storage import append_line

EXPECTED = Path.home() / ".config/factory/claude_account"
CLAUDE = "/usr/local/bin/claude"


def current_account() -> str:
    try:
        result = subprocess.run(
            [CLAUDE, "auth", "status", "--json"], capture_output=True, text=True, timeout=15,
        )
        status = json.loads(result.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""
    if not isinstance(status, dict) or result.returncode or not status.get("loggedIn"):
        return ""
    email = status.get("email")
    if isinstance(email, str) and re.fullmatch(r"[^\s@]+@[^\s@]+", email):
        return email
    return ""


def main(job: str) -> None:
    account = current_account()
    print(f"Аккаунт фонового Claude: {account or 'не определён по claude auth status'}", flush=True)
    try:
        expected = EXPECTED.read_text().strip()
    except FileNotFoundError:
        return
    except OSError:
        print("Ожидаемый аккаунт Claude: файл конфигурации недоступен")
        return
    if not expected:
        return
    if account and account.casefold() == expected.casefold():
        return
    if not account:
        print("Сверка с ожидаемым аккаунтом Claude невозможна")
        return
    message = f"Аккаунт фонового Claude {account} отличается от ожидаемого в {EXPECTED.name}"
    print(message, flush=True)
    stamp = datetime.now().strftime("%d.%m %H:%M")
    append_line(ROOT / "knowledge/queue/STATUS.md", f"\n- Сторож Claude · {stamp} · [{job}] {message}\n")


if __name__ == "__main__":
    main(sys.argv[1])
