#!/usr/bin/env python3
"""Нарезка речи КОДОМ, без решений агента (24.11, её «сделай как видишь сам»; причина — агент резал смысл и концовки).
Оставляет ВСЕ слова. Убирает только: 1) паразиты э/ээ/эм/мм; 2) точные дубли — фраза из ≥6 слов, сказанная заново в пределах
30 слов (оставляем последнюю версию, правило Влада 2-й порции). K=6 защищает анафору («Меняет лишь X / Меняет лишь Y» — разные 6-е слова).
Пишет edl.json и repeats, печатает, что вырезано.
Запуск: python3 tools/auto_edl.py <источник> <№>   затем tools/clip_edl.py <источник> <№>"""
import json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]
src, n = sys.argv[1], int(sys.argv[2])
d = H / "projects/dadaria-reels/media/clip-inserts" / src / f"{n:02d}"
wf = d / "v1/words.json" if (d / "v1/words.json").is_file() else d / "words.json"
w = json.loads(wf.read_text())
norm = lambda t: re.sub(r"[^\wё]", "", t.lower())
t = [norm(x["text"]) for x in w]
FILL = {"э", "ээ", "эээ", "эм", "мм", "ммм", "эмм"}
drop = {i for i, x in enumerate(t) if x in FILL}
repeats, K, WIN = [], 6, 30
i = 0
while i < len(t) - K:
    hit = next((j for j in range(i + 1, min(i + WIN, len(t) - K) + 1) if t[i:i + K] == t[j:j + K]), None)
    if hit:
        repeats.append([i, hit]); drop.update(range(i, hit)); i = hit
    else:
        i += 1
edl = {"segments": [{"from": 0, "to": len(w) - 1, "drop": sorted(drop)}], "max_gap": 0.2, "repeats": repeats,
       "_auto": "tools/auto_edl.py — все слова, кроме паразитов и точных дублей"}
if (d / "edl.json").is_file() and not (d / "edl.agent.json").is_file():
    (d / "edl.agent.json").write_text((d / "edl.json").read_text())  # старая нарезка агента — для сравнения
(d / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))
for a, b in repeats:
    print("дубль, оставлена последняя версия:", " ".join(x["text"].strip() for x in w[a:b + K]))
fill_drop = len([i for i in drop if t[i] in FILL])
print(f"слов {len(w)}, вырезано {len(drop)} (паразиты {fill_drop}, дубли {len(repeats)})")
# ЗАМОК 24.11: >15% речи вырезано не-паразитами → СТОП; хук (первые 5с) вырезан → СТОП
meaningful_drop = len([i for i in drop if t[i] not in FILL])
if len(w) > 0 and meaningful_drop > 0.15 * len(w):
    pct = 100 * meaningful_drop // len(w)
    print(f"СТОП: вырезано {meaningful_drop}/{len(w)} слов ({pct}%) — подозрительно много дублей. Исправь edl.json и пересобери.")
    sys.exit(2)
hook_cut = [i for i in range(len(w)) if w[i].get("startMs", 0) < 5000 and i in drop and t[i] not in FILL]
if hook_cut:
    print(f"СТОП: хук вырезан ({len(hook_cut)} слов в первых 5с). Проверь начало записи и edl.json.")
    sys.exit(2)
