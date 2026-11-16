"""Stop-хук Claude Code: не даёт закончить ответ, если паспорт изменений отстал от работы.

Подключён в .claude/settings.json (событие Stop). Читает JSON хука из stdin; если хук уже сработал в этом ответе
(stop_hook_active), молчит, чтобы не зациклиться. Блокирует один раз и объясняет, что дописать, когда в незакоммиченных
изменениях:
  - тронут код (engine/, tools/), а knowledge/CHANGELOG.md нет;
  - тронут план ролика (scripts/plans/*.py, src/**/*-plan.json), а ни один PASSPORT.md нет;
  - tools/check.py находит нарушения.
При двух агентах (Claude и Codex, t-stop-hook-two-agents 15.11) судит только файлы ЭТОГО чата: из транскрипта (`transcript_path`
во входе хука) берутся пути из вызовов Edit/Write и команд Bash; чужие незакоммиченные правки не требуют записи. Без транскрипта —
весь git status, как раньше.
Ручной запуск: echo '{}' | python3 tools/stop_check.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

FACTORY = Path(__file__).resolve().parent.parent
CODE = re.compile(r"^(engine/|tools/)")
PLAN = re.compile(r"^engine/remotion/(scripts/plans/.+\.py|src/.+-plan\.json)$")


def changed() -> list[str]:
    out = subprocess.run(["git", "-C", str(FACTORY), "status", "--porcelain", "-uall"], capture_output=True, text=True).stdout
    paths = []
    for line in out.splitlines():
        p = line[3:].split(" -> ")[-1].strip('"')
        paths.append(p)
    return paths


QUIET = re.compile(r"\d?>&\d|\d?>\s*/dev/null")  # перенаправления, которые ничего не пишут в дом
TOOLS = re.compile(r"(sed -i|\btee\b|\bcp\b|\bmv\b|\brm\b|git (checkout|restore|apply|stash))")
PY_WRITE = re.compile(r"open\([^)]*,\s*[\"'][wa]|write_text|json\.dump")


def bash_writes(cmd: str, p: str) -> bool:
    """Пишет ли команда Bash именно в этот файл: перенаправление в него, sed -i/cp/mv/tee с ним, или скрипт Python, где путь стоит
    отдельной строкой в кавычках и есть запись. Просто упомянуть путь (git diff, grep, текст примера) — не запись."""
    name = re.escape(p)
    if re.search(r">>?\s*[\"']?[^\s\"'|;&]*" + name, QUIET.sub("", cmd)):
        return True
    if re.search(TOOLS.pattern + r"[^;|&\n]*" + name, cmd):
        return True
    return bool(re.search(r"[\"']([^\"'\s]*/)?" + name + r"[\"']", cmd) and PY_WRITE.search(cmd))


def touched_by_chat(transcript: str | None, paths: list[str]) -> list[str] | None:
    """Какие из незакоммиченных путей упомянуты в вызовах инструментов этого чата; None — транскрипта нет."""
    if not transcript or not Path(transcript).is_file():
        return None
    calls, direct, cmds = [], [], []
    for line in Path(transcript).read_text(encoding="utf-8", errors="ignore").splitlines():
        try:
            msg = json.loads(line).get("message") or {}
        except (json.JSONDecodeError, AttributeError):
            continue
        for c in msg.get("content") or [] if isinstance(msg.get("content"), list) else []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                inp = c.get("input") or {}
                # 16.11 (её «разрешаю править проверку»): чтение чужого файла (git diff, sed -n, grep) не делает его «своим» —
                # команда Bash считается, только если она что-то пишет
                cmds.append(str(inp.get("command", "")))
                calls.append(" ".join([str(inp.get("file_path", "")), str(inp.get("notebook_path", ""))]))
                direct += [Path(str(inp[k])).name for k in ("file_path", "notebook_path") if inp.get(k)]
    text = "\n".join(calls)
    files = subprocess.run(["git", "-C", str(FACTORY), "ls-files"], capture_output=True, text=True).stdout.splitlines()
    from collections import Counter
    common = Counter(Path(f).name for f in set(files) | set(paths))  # plan.json, README.md… — по одному имени не узнать, чей
    return [p for p in paths if p in text or any(bash_writes(c, p) for c in cmds) or (common[Path(p).name] == 1 and Path(p).name in direct)]


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        payload = {}
    if payload.get("stop_hook_active"):
        return 0

    paths = changed()
    mine = touched_by_chat(payload.get("transcript_path"), paths)
    if mine is not None:  # два агента в доме: судим только своё
        paths = mine
    reasons = []
    if any(CODE.match(p) for p in paths) and "knowledge/CHANGELOG.md" not in paths:
        reasons.append("изменён код (engine/ или tools/), а в knowledge/CHANGELOG.md нет записи: допиши запись по формату из шапки файла")
    if any(PLAN.match(p) for p in paths) and not any(p.endswith("PASSPORT.md") for p in paths):
        reasons.append("изменён план ролика, а его PASSPORT.md не обновлён: запиши правку/версию в projects/<проект>/videos/<ролик>/PASSPORT.md и перегенерируй SCORE.md (tools/score.py --keep)")
    check = subprocess.run([sys.executable, str(FACTORY / "tools/check.py"), "--quiet"], capture_output=True, text=True)
    if check.returncode != 0:
        reasons.append("tools/check.py нашёл нарушения:\n" + check.stdout.strip())

    if reasons:
        print(json.dumps({"decision": "block", "reason": "Паспорт изменений отстаёт:\n- " + "\n- ".join(reasons)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
