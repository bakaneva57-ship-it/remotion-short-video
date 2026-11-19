"""Мозг вкуса: эталоны её «да/нет» из Базы и замер совпадения Критика с ней (architecture/taste-brain-v0.1.md)."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from . import events as E
from .paths import FACTORY as ROOT, KNOWLEDGE, PROJECTS

OUT = KNOWLEDGE / "cd/etalons"
CAROUSELS = PROJECTS / "dadaria-reels/carousels"
CRITERIA = ("clarity", "story", "interest", "voice", "facts", "visual", "cta")

# Темы её реплик: по ним Критик и продюсер ищут «что она уже говорила про это».
THEMES: list[tuple[str, tuple[str, ...]]] = [
    ("фото и внешность", ("фото", "губ", "акне", "кож", "это не я", "волос", "чёлк", "челк", "лицо", "картинк", "кадр")),
    ("логика и история", ("логик", "смысл", "мысл", "понятн", "истори", "связ", "вывод")),
    ("текст и голос", ("текст", "слов", "заголов", "фраз", "пишем", "звучит", "по-человечески", "опечат")),
    ("контраст и читаемость", ("контраст", "сливают", "не видно", "не читается", "затемн", "фон")),
    ("хук и обложка", ("хук", "первый слайд", "обложк", "первом слайде", "начал")),
    ("повторы", ("повтор", "дублир", "одно и то же", "одну и ту же")),
    ("вставки и монтаж", ("вставк", "склейк", "мем", "сток", "на весь экран", "пауз")),
    ("шрифт и оформление", ("шрифт", "плашк", "рамк", "цвет", "оформлен")),
]
LIKE = ("нравится", "хорошо", "супер", "класс", "круто", "огонь", "ок", "отлично", "прикольно", "выглядит хорошо")
SKIP = ("проверка", "тест")


def _theme(q: str) -> list[str]:
    q = q.lower()
    return [name for name, keys in THEMES if any(k in q for k in keys)] or ["другое"]


def _sign(q: str, kind: str | None) -> str:
    q = q.lower()
    if kind == "like":
        return "да"
    fixy = any(w in q for w in ("нужно", "надо", "поменя", "убери", "замени", "не ", "плохо", "стрём"))
    if any(re.search(rf"\b{w}\b", q) for w in LIKE) and not fixy:
        return "да"
    return "нет"


def collect() -> list[dict[str, Any]]:
    """Все её высказывания-оценки из Базы + отказы от фото из rejected-assets.json."""
    rows = []
    for ev, _f, _n in E.iter_events():
        if ev.get("actor") != "user":
            continue
        t, d = ev["type"], ev.get("data") or {}
        if t == "feedback.said":
            q = str(d.get("quote", ""))
        elif t == "question.answered":
            q = str(d.get("text", ""))
        elif t == "clip.decision":
            q = f"нарезка: {d.get('verdict')}"
        else:
            continue
        if len(q) < 4 or any(q.lower().startswith(s) for s in SKIP):
            continue
        sign = ("да" if d.get("verdict") == "take" else "нет") if t == "clip.decision" else _sign(q, d.get("kind"))
        rows.append(dict(id=ev["id"], time=ev["time"], subject=ev.get("subject", ""), type=t, quote=q.strip(),
                         sign=sign, themes=_theme(q)))
    for f in sorted(CAROUSELS.glob("*/rejected-assets.json")):
        try:
            data = json.loads(f.read_text())
        except Exception:
            continue
        for r in data.get("rejected", []):
            rows.append(dict(id=r.get("event") or f"{f.parent.name}:{r.get('file')}", time="", subject=f"carousel:{f.parent.name}",
                             type="asset.rejected", quote=f"{r.get('file')}: {r.get('reason')}", sign="нет",
                             themes=["фото и внешность"]))
    return rows


def build() -> dict[str, Any]:
    rows = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "etalons.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    by = defaultdict(list)
    for r in rows:
        for th in r["themes"]:
            by[th].append(r)
    lines = ["# Эталоны: её «да» и «нет» (собрано кодом, не править руками)",
             "", f"Собрано `tools/factory taste build` {datetime.now():%d.%m.%Y %H:%M}: {len(rows)} реплик "
             f"(да {sum(r['sign'] == 'да' for r in rows)}, нет {sum(r['sign'] == 'нет' for r in rows)}). Полный список — etalons.jsonl.",
             "Как читать: Критик перед оценкой находит тему своего пункта и проверяет, не повторяется ли её прошлое «нет»; продюсер — до сборки.",
             "Знак «да/нет» определён по словам, может ошибаться; цитата — первоисточник.", ""]
    order = [n for n, _ in THEMES] + ["другое"]
    for th in order:
        items = sorted(by.get(th, []), key=lambda r: r["time"], reverse=True)
        if not items:
            continue
        lines.append(f"## {th} ({len(items)})")
        for r in items[:12]:
            subj = r["subject"].split("/")[-1]
            lines.append(f"- **{r['sign']}** {r['time'][:10]} {subj}: «{r['quote'][:220]}»")
        lines.append("")
    (OUT / "etalons.md").write_text("\n".join(lines))
    return dict(total=len(rows), themes={k: len(v) for k, v in by.items()}, file=str(OUT / "etalons.md"))


def _reviews(folder: Path) -> list[tuple[float, dict[str, Any], str]]:
    out = []
    for f in [folder / "critic/taste.json", *folder.glob("old*/critic/taste.json")]:
        if f.is_file():
            try:
                out.append((f.stat().st_mtime, json.loads(f.read_text()), str(f.relative_to(ROOT))))
            except Exception:
                pass
    return sorted(out, key=lambda x: x[0])


def _passed(t: dict[str, Any]) -> tuple[bool, float | None]:
    c = t.get("criteria") or {}
    try:
        scores = [c[k]["score"] for k in CRITERIA]
    except Exception:
        return False, None
    avg = round(sum(scores) / len(scores), 1)
    return (avg >= 85 and min(scores) >= 80 and not t.get("blockers")), avg


def agree(*, since: datetime | None = None, until: datetime | None = None,
          write: bool = True) -> dict[str, Any]:
    """Её правки каруселей против последней рецензии Критика ДО правки."""
    folders = {p.name[:2]: p for p in CAROUSELS.iterdir() if p.is_dir() and p.name[:2].isdigit()}
    pairs, match, miss, nodata = [], 0, 0, 0
    for r in collect():
        m = re.search(r"carousel-(\d\d)", r["subject"])
        if r["type"] != "feedback.said" or not m or m.group(1) not in folders or not r["time"]:
            continue
        when = datetime.fromisoformat(r["time"]).timestamp()
        if (since is not None and when < since.timestamp()) or (until is not None and when > until.timestamp()):
            continue
        before = [x for x in _reviews(folders[m.group(1)]) if x[0] <= when]
        row = dict(carousel=folders[m.group(1)].name, time=r["time"], her=r["sign"], quote=r["quote"][:300], id=r["id"])
        if not before:
            nodata += 1
            row.update(critic=None)
        else:
            _, t, path = before[-1]
            ok, avg = _passed(t)
            row.update(critic="допуск" if ok else "на правки", score=avg, review=path,
                       critic_said=[str(b)[:160] for b in (t.get("blockers") or [])][:5], caught=None)
            agreed = (ok and r["sign"] == "да") or (not ok and r["sign"] == "нет")
            row["agreed"] = agreed
            match += agreed
            miss += not agreed
        pairs.append(row)
    judged = match + miss
    share = match / judged if judged else None
    if not write:
        return dict(match=match, judged=judged, share=share, nodata=nodata)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pairs.jsonl").write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in pairs))
    lines = ["# Совпадение Критика с ней (каруселям, по вердикту)", "",
             f"Посчитано `tools/factory taste agree` {datetime.now():%d.%m.%Y %H:%M}. Цель ≥ 80 %.", "",
             f"**Совпало {match} из {judged}" + (f" ({share:.0%})**" if share is not None else "**") +
             f"; без рецензии до её правки: {nodata}.", "",
             "Промах = Критик дал допуск, а она прислала правку (или Критик завернул то, что ей понравилось).", "",
             "## Промахи (что Критик пропустил)"]
    for p in pairs:
        if p.get("agreed") is False:
            lines.append(f"- {p['time'][:16]} {p['carousel']} (Критик {p['critic']} {p['score']}): «{p['quote'][:200]}»")
    (OUT / "agreement.md").write_text("\n".join(lines) + "\n")
    return dict(match=match, judged=judged, share=share, nodata=nodata, file=str(OUT / "agreement.md"))
