#!/usr/bin/env python3
"""Проверяет, есть ли у ролика одобренная отметка в Студии (best/good/ok).

Использование: python3 tools/is_approved.py <префикс_имени>
  Выход 0  — ролик одобрен (не трогать)
  Выход 1  — ролик не одобрён или не найден
  Выход 2  — ошибка (неверный аргумент)

Пример: python3 tools/is_approved.py "yujisi-7"
"""
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

APPROVED = {"best", "good", "ok"}


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: is_approved.py <video_name_prefix>", file=sys.stderr)
        sys.exit(2)
    prefix = sys.argv[1].lower()
    try:
        from engine.factory import events as E
    except ImportError as exc:
        print(f"import error: {exc}", file=sys.stderr)
        sys.exit(1)

    last: dict[str, str] = {}
    for e in E.find("decision.recorded"):
        if e["data"].get("kind") == "mark":
            last[e["subject"].lower()] = e["data"]["mark"]

    for subj, mark in last.items():
        if prefix in subj and mark in APPROVED:
            sys.exit(0)
    sys.exit(1)


if __name__ == "__main__":
    main()
