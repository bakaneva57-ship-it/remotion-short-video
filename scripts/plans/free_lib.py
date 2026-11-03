"""Помощники для «свободных» монтажей (эксперименты 31.10.2026): подписи из слов клипа, запись плана для src/free/FreeReel.tsx."""

import json
import re
from pathlib import Path

MASK = [(r"(?i)(п)о?(х)уй", r"\1*\2*й"), (r"(?i)(о)х(уенн)", r"\1*\2"), (r"(?i)(вс)р(атый)", r"\1*\2"), (r"(?i)(п)изд", r"\1*зд"), (r"(?i)(х)ерового", r"\1*рового"),
        (r"(?i)(н)ахуй", r"\1*уй")]
STOP = {"и", "в", "на", "я", "не", "что", "это", "то", "как", "ты", "он", "а", "но", "с", "у", "же", "ли", "бы", "по", "из", "за", "от"}


def clean(t: str, fixes: list) -> str:
    for a, b in fixes + MASK:
        t = re.sub(a, b, t)
    return t


def lines(name: str, fixes: list | None = None, group: int = 3, maxchars: int = 24, d: str = "v4", seq: list | None = None) -> list:
    """Слова клипа public/<d>/<name>-words.json → строки подписей по group слов; акцент на самом длинном слове строки."""
    words = json.loads(Path(f"public/{d}/{name}-words.json").read_text())
    toks = []
    for w in words:
        t = clean(w["text"].strip(), fixes or [])
        if t.strip(" .…-"):
            toks.append((t, w["startMs"] / 1000, w["endMs"] / 1000))
    for pat, rep in (seq or []):  # замены по последовательности слов: ["ты", "00"] → ["тысячу"] (время от первого до последнего слова)
        i = 0
        while i <= len(toks) - len(pat):
            if [x[0].strip(" ,.?!:«»").lower() for x in toks[i:i + len(pat)]] == [p.lower() for p in pat]:
                a0, b0 = toks[i][1], toks[i + len(pat) - 1][2]
                step = (b0 - a0) / len(rep)
                toks[i:i + len(pat)] = [(r, a0 + k * step, a0 + (k + 1) * step) for k, r in enumerate(rep)]
                i += len(rep)
            else:
                i += 1
    out, cur = [], []
    for i, tk in enumerate(toks):
        cur.append(tk)
        text = " ".join(x[0] for x in cur)
        end_sentence = tk[0].endswith((".", "?", "!", ","))
        if len(cur) >= group or len(text) >= maxchars or end_sentence:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    res = []
    for k, ln in enumerate(out):
        text = " ".join(x[0] for x in ln)
        ws = text.split(" ")
        hi = max(range(len(ws)), key=lambda j: (ws[j].lower().strip(".,?!") not in STOP, len(ws[j])))
        end = out[k + 1][0][1] - 0.02 if k + 1 < len(out) else ln[-1][2] + 0.25
        res.append({"from": round(ln[0][1], 2), "to": round(max(end, ln[-1][2]), 2), "text": text, "hi": [hi]})
    return res


def save(plan: dict, out: str) -> None:
    Path(out).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{out}: {len(plan['items'])} вставок, {len(plan.get('sfx', []))} звуков, {plan['end']} с")


M = "free/m/"
SF = "free/sfx/"
