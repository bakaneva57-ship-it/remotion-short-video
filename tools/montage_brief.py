#!/usr/bin/env python3
"""Бриф монтажёру (21.11): всё, что она уже сказала, — в один файл, который обязателен в любом задании на монтаж.
Почему: правки лежали в Базе и styles/*.md, но не попадали в задание автомонтажёра («говорю со стеной»).
Запуск: python3 tools/montage_brief.py <video:проект/ролик> <style:id> → knowledge/briefs/<ролик>.md (путь печатает)."""
import json
import re
import sqlite3
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
DB = HOME / ".cache" / "base.sqlite"
INSERT_RULES = """## Как ставить вставки (обязательно, решение 21.11 после разбора «чайки на миньонах»)
1. Вставка — на МЫСЛЬ фразы, не на отдельное слово (её правка 13.11 «по контексту, не по слову»).
2. Для каждой вставки строка: фраза → мысль → что именно на картинке.
3. Источник по порядку: мем (scripts/meme_fetch.py, Tenor) → её скрин/экран/рефы → её галерея (tools/photos_find.py) → сток последним.
4. Каждого кандидата ОТКРЫТЬ (контактный лист кадров) и одной фразой написать, что на нём видно. Не совпало с мыслью — отклонить.
5. Пустое место лучше вставки мимо. Её прошлые правки к этому ролику (ниже) — выполнить все, не заменять своими идеями.
"""


def q(con, sql, *a):
    return con.execute(sql, a).fetchall()


def main(video: str, style: str) -> Path:
    con = sqlite3.connect(DB)
    out = [f"# Бриф монтажёру: {video}", "", INSERT_RULES]
    hook = HOME / "knowledge" / "rules" / "hook-start.md"  # 21.11: правила хука шли в исследовании, не в бриф
    if hook.exists():
        out += ["## Старт ролика — хук (обязательно)", *[l for l in hook.read_text().splitlines() if re.match(r"\d\.", l)], ""]
    sname = style.split(":", 1)[-1]
    sf = HOME / "knowledge" / "styles" / f"{sname}.md"
    if sf.exists():
        txt = sf.read_text()
        hist = [l for l in txt.splitlines() if re.match(r"- \d{1,2}\.\d{2}", l) or "Её прав" in l or "её прав" in l]
        out += [f"## Её правки к стилю ({sf.relative_to(HOME)})", *hist, ""]
    notes = q(con, "select time,data from events where subject=? and type in ('note.added','decision.recorded') or (subject=? and data like '%\"kind\": \"note\"%') order by time", video, video)
    out.append("## Её заметки к этому ролику (выполнить все)")
    for t, d in notes:
        d = json.loads(d)
        if d.get("quote"):
            out.append(f"- {t[:16]} {('[' + str(d.get('timecode')) + '] ') if d.get('timecode') else ''}{d['quote']}")
    out += ["", "## Её выборы вставок (примеры «да» и «нет»)"]
    for t, d in q(con, "select time,data from events where data like '%insert_pick%' order by time desc limit 40"):
        d = json.loads(d)
        out.append(f"- {d.get('verdict')}: «{d.get('phrase')}» → {d.get('own') or d.get('scene')}")
    p = HOME / "knowledge" / "briefs" / f"{video.split('/')[-1]}.md"
    p.parent.mkdir(exist_ok=True)
    p.write_text("\n".join(out) + "\n")
    return p


if __name__ == "__main__":
    print(main(sys.argv[1], sys.argv[2]))
