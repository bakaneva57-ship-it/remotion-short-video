#!/usr/bin/env python3
"""
Проверяет тему и хук на пересечение с уже снятыми роликами.

Использование:
    python3 tools/idea_check.py "тема" "хук"
    python3 tools/idea_check.py "сколько стоит мультик"

Выводит:
    уже было: <номер> «<тема>» (<хук>) — просмотры: <цифры>
    — или —
    новое ✓
"""

import sys
import re
import csv
import io
from pathlib import Path

TOPICS_FILE = Path(__file__).parent.parent / "knowledge" / "scripts-brain" / "used-topics.md"

STOP_WORDS = {
    "и", "в", "на", "с", "к", "у", "о", "из", "за", "по", "при", "для",
    "что", "как", "это", "не", "но", "или", "а", "же", "бы", "ли",
    "я", "ты", "он", "она", "мы", "вы", "они", "мой", "твой", "её",
    "который", "которая", "которые", "тебе", "мне", "своих",
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "it", "this", "that", "are", "was",
}

def tokenize(text: str) -> set[str]:
    words = re.findall(r"[а-яёa-z0-9]+", text.lower())
    return {w for w in words if w not in STOP_WORDS and len(w) > 2}

def parse_tables(md_text: str) -> list[dict]:
    """Извлекает строки из всех markdown-таблиц файла."""
    rows = []
    headers: list[str] = []
    in_table = False

    for line in md_text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            in_table = False
            headers = []
            continue

        cells = [c.strip() for c in line.split("|")[1:-1]]

        if not in_table:
            # первая строка таблицы — заголовок
            headers = cells
            in_table = True
            continue

        if re.match(r"^[-:| ]+$", line):
            # разделитель
            continue

        if headers and len(cells) >= len(headers):
            rows.append(dict(zip(headers, cells)))

    return rows

def score(query_tokens: set[str], row: dict) -> int:
    """Считает число совпавших токенов между запросом и строкой таблицы."""
    row_text = " ".join(row.values())
    row_tokens = tokenize(row_text)
    return len(query_tokens & row_tokens)

def main():
    if len(sys.argv) < 2:
        print("Использование: python3 tools/idea_check.py \"<тема>\" [\"<хук>\"]")
        sys.exit(1)

    query_parts = sys.argv[1:]
    query_text = " ".join(query_parts)
    query_tokens = tokenize(query_text)

    if not TOPICS_FILE.exists():
        print(f"Файл не найден: {TOPICS_FILE}")
        sys.exit(1)

    md = TOPICS_FILE.read_text(encoding="utf-8")
    rows = parse_tables(md)

    # колонки с темой и хуком (разные названия в разных секциях)
    TOPIC_COLS = {"Тема", "тема"}
    HOOK_COLS = {"Хук (первая фраза/плашка)", "Хук/подтема", "Хук (первый слайд)", "хук"}
    NUM_COLS = {"№", "Код", "код"}
    VIEWS_COLS = {"Просмотры", "просмотры"}

    matches: list[tuple[int, dict]] = []

    for row in rows:
        sc = score(query_tokens, row)
        if sc >= 2:
            matches.append((sc, row))

    if not matches:
        print("новое ✓")
        return

    matches.sort(key=lambda x: -x[0])

    print(f"уже было ({len(matches)} совпадени{'е' if len(matches) == 1 else 'я'}):")
    for sc, row in matches[:5]:
        num = next((row[k] for k in NUM_COLS if k in row), "?")
        topic = next((row[k] for k in TOPIC_COLS if k in row), "")
        hook = next((row[k] for k in HOOK_COLS if k in row), "")
        views = next((row[k] for k in VIEWS_COLS if k in row), "нет цифр")

        hook_part = f" — хук: «{hook}»" if hook and hook != "—" else ""
        views_part = f" — просмотры: {views}"
        print(f"  [{num}] {topic}{hook_part}{views_part}  (совпало слов: {sc})")

if __name__ == "__main__":
    main()
