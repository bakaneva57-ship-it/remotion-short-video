"""Расшифровка ролика партии строками «индекс время слово» (6.11.2026) — чтобы писать FIX/ACCENT/CUTS/INSERTS без лишних токенов.
Запуск из engine/remotion: python3 scripts/plans/tenfold_words.py public/<код>/<клип>-words.json   (по 12 слов в строке)"""
import json
import sys

ws = json.load(open(sys.argv[1]))
row = []
for i, w in enumerate(ws):
    row.append(f"{i}:{w['startMs'] / 1000:.2f}:{w['text'].strip()}")
    if len(row) == 12 or i == len(ws) - 1:
        print(" ".join(row))
        row = []
print(f"# слов {len(ws)}, конец {ws[-1]['endMs'] / 1000:.2f} с")
