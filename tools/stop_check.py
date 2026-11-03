"""Stop-хук Claude Code: не даёт закончить ответ, если паспорт изменений отстал от работы.

Подключён в .claude/settings.json (событие Stop). Читает JSON хука из stdin; если хук уже сработал в этом ответе
(stop_hook_active), молчит, чтобы не зациклиться. Блокирует один раз и объясняет, что дописать, когда в незакоммиченных
изменениях:
  - тронут код (engine/, tools/), а knowledge/CHANGELOG.md нет;
  - тронут план ролика (scripts/plans/*.py, src/**/*-plan.json), а ни один PASSPORT.md нет;
  - tools/check.py находит нарушения.
Ручной запуск: echo '{}' | python3 tools/stop_check.py
"""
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


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        payload = {}
    if payload.get("stop_hook_active"):
        return 0

    paths = changed()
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
