"""Партитура ролика из его плана JSON: посекундная таблица «речь / вставка / текст / звук / приём» в Markdown.

Запуск:  python3 tools/score.py <план.json> [--title "Название"] [--keep SCORE.md] [--out SCORE.md]
  <план.json>  план из engine/remotion/src/nata/*-plan.json (набор «как Ната») или src/free/*-plan.json (свободный движок)
  --keep       взять раздел «## Замысел» из существующей партитуры (ручные пометки не теряются)
  --out        записать в файл (иначе печать в stdout)
Формат партитуры: knowledge/templates/SCORE.md.
"""
import argparse
import json
import re
from pathlib import Path


def fmt(t: float) -> str:
    m, s = divmod(max(t, 0.0), 60)
    return f"{int(m)}:{s:04.1f}"


def short(s: str, n: int = 60) -> str:
    s = re.sub(r"\s+", " ", str(s)).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def media_name(src) -> str:
    if isinstance(src, list):
        return " + ".join(media_name(x) for x in src)
    return Path(str(src)).name if src else ""


def nata_tracks(p: dict):
    """Набор «как Ната»: phrases (плашки речи), windows/inserts (вставки), punches, sfx, title."""
    speech = []
    for ph in p.get("phrases", []):
        text = " / ".join(pl.get("text", "") for pl in ph.get("plates", [])) or ph.get("text", "")
        speech.append((ph["from"], ph["to"], text, ph.get("place", "")))
    visuals = []
    for w in p.get("windows", []):
        what = media_name(w.get("src") or w.get("imgs") or w.get("ui") or w.get("phone") or "")
        kind = "хук" if w.get("hook") else ("ui" if w.get("ui") else "окно")
        if w.get("bg"):
            kind += f", фон {w['bg']}"
        visuals.append((w["from"], w["to"], f"{kind}: {what}", w.get("text") or ""))
    for ins in p.get("inserts", []):
        visuals.append((ins["from"], ins["to"], f"весь экран: {media_name(ins.get('src', ''))}", ins.get("bg", "")))
    texts = []
    if p.get("title"):
        t = p["title"]
        texts.append((t.get("from", 0), t.get("to", 3), f"заголовок «{t.get('text', '')}»"))
    for pu in p.get("punches", []):
        texts.append((pu.get("from", pu.get("at", 0)), pu.get("to", pu.get("at", 0) + 1), f"акцент «{pu.get('text', '')}»"))
    sounds = [(s.get("at", 0), media_name(s.get("src", ""))) for s in p.get("sfx", [])]
    sounds += [(w["from"], media_name(w["sfx"])) for w in p.get("windows", []) if w.get("sfx")]
    tricks = []
    return speech, visuals, texts, sounds, tricks


def free_tracks(p: dict):
    """Свободный движок: captions.lines, items, sfx, music, grade, camera, flashes, vignette."""
    caps = p.get("captions", {})
    speech = [(c["from"], c["to"], c.get("text", ""), caps.get("style", "")) for c in caps.get("lines", [])]
    visuals, texts = [], []
    for it in p.get("items", []):
        kind = it.get("kind", "")
        if kind in {"term", "text", "label", "title"}:
            texts.append((it["from"], it["to"], f"{kind}: {short(it.get('text', ''), 50)}"))
        else:
            visuals.append((it["from"], it["to"], f"{kind}: {media_name(it.get('src', ''))}", it.get("text", "")))
    sounds = [(s.get("at", 0), media_name(s.get("src", ""))) for s in p.get("sfx", [])]
    tricks = []
    for g in p.get("grade", []):
        tricks.append((g["from"], g["to"], f"цвет: {short(g.get('filter', ''), 40)}"))
    for c in p.get("camera", []):
        tricks.append((c["from"], c["to"], f"камера {c.get('s0', 1)}→{c.get('s1', 1)}"))
    for f in p.get("flashes", []):
        tricks.append((f["at"], f["at"] + f.get("dur", 0.2), f"вспышка {f.get('color', '')}"))
    return speech, visuals, texts, sounds, tricks


def rusu_tracks(p: dict):
    """План «Русу + Тимочко» (captions — список, shots/cards/fulls/windows): подписи, вставки, карточки, смены крупности."""
    speech = [(c["from"], c["to"], " ".join(w["text"] for w in c["words"]), "") for c in p["captions"]]
    visuals = [(c["from"], c["to"], f"весь экран: {media_name(c['src'])}", c.get("why", "")) for c in p.get("fulls", [])]
    visuals += [(w["from"], w["to"], f"окно: {media_name(w['src'])}", w.get("why", "")) for w in p.get("windows", [])]
    texts = [(c["from"], c["to"], f"карточка «{c['text']}»") for c in p.get("cards", [])]
    sounds = [(c["from"], "pop-whoosh") for c in p.get("cards", [])] + [(c["from"], "swish") for c in p.get("fulls", [])]
    tricks = [(s["from"], s["to"], f"план ×{s['zoom']}") for s in p.get("shots", [])]
    return speech, visuals, texts, sounds, tricks


def build(plan: dict, title: str, intent: str) -> str:
    is_free = ("captions" in plan and isinstance(plan["captions"], dict)) or "items" in plan
    track = rusu_tracks if isinstance(plan.get("captions"), list) else free_tracks if is_free else nata_tracks
    speech, visuals, texts, sounds, tricks = track(plan)
    end_raw = plan.get("end")  # число или {"from", "hold"} (план «как Тенфолд»)
    end = float(plan["duration"] if isinstance(end_raw, dict) and plan.get("duration") else end_raw
                or max([s[1] for s in speech] + [v[1] for v in visuals] + [0]))
    starts = sorted({round(s[0], 2) for s in speech} | {round(v[0], 2) for v in visuals} | {round(t[0], 2) for t in texts} | {0.0})
    rows = []
    for i, a in enumerate(starts):
        b = starts[i + 1] if i + 1 < len(starts) else end

        def starting(items, at=0):
            return [x for x in items if a <= x[at] < b]

        sp = " ".join(short(x[2], 70) for x in starting(speech))
        vi = "; ".join(f"{x[2]} ({fmt(x[0])}–{fmt(x[1])})" for x in starting(visuals))
        tx = "; ".join(x[2] for x in starting(texts))
        so = ", ".join(x[1] for x in starting(sounds))
        tr = "; ".join(x[2] for x in starting(tricks))
        if sp or vi or tx or so or tr:
            rows.append(f"| {fmt(a)} | {sp} | {vi} | {tx} | {so} | {tr} |")

    covered, reach = 0.0, 0.0  # объединение интервалов: одновременные вставки не считаются дважды
    for a, b, *_ in sorted(visuals):
        a, b = max(a, reach), min(b, end)
        if b > a:
            covered += b - a
            reach = b
    cuts = sorted({round(x, 2) for v in visuals for x in v[:2] if 0 < x < end})
    shots = len(cuts) + 1
    out = [
        f"# Партитура: {title}",
        "",
        f"> Сгенерировано `tools/score.py` из `{plan.get('_source', 'плана')}` ({'свободный движок' if is_free else 'набор «как Ната»'}). "
        "Ручные пометки только в «Замысел»; перегенерировать с `--keep`.",
        "",
        "## Замысел",
        intent.strip() or "_(заполнить: хук, драматургия, темп, музыка, финал)_",
        "",
        "## Дорожки",
        "| Время | Речь (подпись) | Кадр / вставка | Текст на экране | Звук | Приём |",
        "|---|---|---|---|---|---|",
        *rows,
        "",
        "## Сводка",
        f"- Длительность: {fmt(end)} ({end:.1f} с); фраз речи: {len(speech)}; вставок: {len(visuals)}; текстов: {len(texts)}; звуков: {len(sounds)}.",
        f"- Монтажных точек вставок: {len(cuts)}, средняя длина кадра ≈ {end / shots:.1f} с.",
        f"- Вставки на экране ≈ {min(covered / end, 1) * 100:.0f}% времени, только говорящая ≈ {max(0, 1 - covered / end) * 100:.0f}%.",
    ]
    if plan.get("music"):
        out.append(f"- Музыка: {media_name(plan['music'].get('src', ''))}, громкость {plan['music'].get('volume', '')}.")
    if plan.get("theme"):
        out.append(f"- Тема: {json.dumps(plan['theme'], ensure_ascii=False)}.")
    return "\n".join(out) + "\n"


def read_intent(path: Path) -> str:
    if not path.exists():
        return ""
    m = re.search(r"## Замысел\n(.*?)(?=\n## )", path.read_text(), re.S)
    return m.group(1) if m else ""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("plan")
    ap.add_argument("--title", default="")
    ap.add_argument("--keep", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text())
    plan["_source"] = Path(a.plan).name
    intent = read_intent(Path(a.keep)) if a.keep else ""
    text = build(plan, a.title or Path(a.plan).stem, intent)
    if a.out:
        Path(a.out).write_text(text)
        print("записано:", a.out)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
