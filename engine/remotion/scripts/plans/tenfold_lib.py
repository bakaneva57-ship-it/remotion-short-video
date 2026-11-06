"""Общая сборка плана «как Тенфолд Марк» (разговорный): слова → фразы 1–4 слова по речи → место подписи по лицу → окна/вставки встык.

Ролик = короткий файл scripts/plans/tenfold_<код>.py со своими FIX, ACCENT, вставками (см. tenfold_opus.py). Спецификация стиля:
knowledge/styles/tenfold.md; правила вставок: knowledge/rules/README.md (5.11 — вставка показывает, а не повторяет подпись).
"""
from __future__ import annotations

import json
from pathlib import Path

NO_SPLIT_AFTER = {"в", "на", "до", "у", "с", "и", "я", "что", "не", "ни", "по", "как", "во", "это", "мой", "так", "куча", "очень",
                  "за", "для", "все", "всё", "вот", "из", "от", "к", "о", "а", "но", "этот", "эта", "это", "свою", "свой"}
NAMES = ("Пусан", "Коре", "Япони", "Кита", "Москв", "Азиат", "Opus", "Claude", "Instagram")  # с заглавной; остальное строчными (стиль §2)
LOW_LIMIT = 0.78   # низ вставки не ниже 78 % (зона кнопок Reels)


def lower(s: str) -> str:
    return s if s.startswith(NAMES) else s[:1].lower() + s[1:]


def clean(s: str) -> str:
    """Пунктуация в подписи — как у автора: почти нет; оставляем только «?» (вопрос слышен и виден)."""
    return s.rstrip(".,—!;:…").replace("«", "").replace("»", "") if not s.endswith("?") else s.replace("«", "").replace("»", "")


def words(path: Path, fix: dict[int, str]) -> list[dict]:
    out = []
    for i, w in enumerate(json.loads(path.read_text())):
        text = fix.get(i, w["text"].strip())
        if not text:
            continue
        parts = text.split()
        a, b = w["startMs"] / 1000, w["endMs"] / 1000
        for k, p in enumerate(parts):
            out.append({"i": i, "text": p, "t": round(a + (b - a) * k / len(parts), 3), "end": round(a + (b - a) * (k + 1) / len(parts), 3)})
    return out


def phrases(ws: list[dict], accent: set[int], duration: float) -> list[dict]:
    out, cur = [], []
    for k, w in enumerate(ws):
        cur.append(w)
        nxt = ws[k + 1] if k + 1 < len(ws) else None
        stop = nxt is None or w["text"][-1] in ".,?!—" or (nxt["t"] - w["end"]) > 0.25 or len(cur) >= 4 or (w["end"] - cur[0]["t"]) > 1.2
        if nxt and w["i"] in accent and nxt["i"] not in accent:
            stop = True
        if nxt and nxt["i"] in accent and w["i"] not in accent and len(cur) >= 2:
            stop = True
        if stop and nxt and w["text"].lower().strip(",") in NO_SPLIT_AFTER and w["text"][-1] not in ".,?!—":
            if len(cur) < 4:
                stop = False
            else:  # предлог/союз не висит в конце фразы — переносим его в следующую («делала | с разными»)
                cur.pop()
                out.append(cur)
                cur = [w]
                continue
        if stop and nxt and w["i"] in accent and nxt["i"] in accent and w["text"][-1] not in ".?!" and len(cur) < 5:
            stop = False
        if stop:
            out.append(cur)
            cur = []
    merged: list[list[dict]] = []  # вспышки < 0,4 с — склеить с соседней (не через точку)
    for p in out:
        short = p[-1]["end"] - p[0]["t"] < 0.4 or merged and merged[-1][-1]["end"] - merged[-1][0]["t"] < 0.4
        if merged and short and len(merged[-1]) + len(p) <= 4 and merged[-1][-1]["text"][-1] not in ".?!":
            merged[-1] = merged[-1] + p
        else:
            merged.append(p)
    res = []
    for n, p in enumerate(merged):
        nxt_start = merged[n + 1][0]["t"] if n + 1 < len(merged) else duration
        res.append({"from": round(p[0]["t"], 3), "to": round(min(nxt_start, p[-1]["end"] + 0.5), 3), "accent": any(w["i"] in accent for w in p),
                    "words": [{"text": lower(clean(w["text"])), "t": w["t"], "accent": w["i"] in accent}
                              for w in p]})
    return res


def chin_at(faces: list, a: float, b: float) -> float:
    """Низ лица ≈ cy + 0,47·размер (faces.json по секундам; сверено с Apple Vision 5.11)."""
    secs = [faces[s] for s in range(int(a), int(b) + 1) if s < len(faces) and faces[s]]
    return max((f[1] + 0.47 * f[2] for f in secs), default=0.6)


def place(ph: list[dict], faces: list) -> None:
    for p in ph:
        chin = chin_at(faces, p["from"], p["to"])
        p["y"] = round(min(0.80, max(0.705, chin + 0.06 + (0.05 if p["accent"] else 0))), 3)


def fit_inserts(ins: list[dict], faces: list) -> None:
    """Вставка внизу — от подбородка (+4 %) до 78 %: верх и высота в px кадра 1920, лицо не закрывается."""
    for i in ins:
        if i["kind"] in ("number",):
            continue
        top = int((chin_at(faces, i["from"], i["to"]) + 0.04) * 1920)
        room = int(LOW_LIMIT * 1920) - top
        if i["kind"] == "screen":
            i["top"], i["height"] = top, max(240, min(i.get("height", 420), room - 46))
        elif i["kind"] in ("comment",):
            i["top"] = top + max(0, room - 130)
        elif i["kind"] in ("banned", "chart"):
            i["top"] = top
        else:
            i["top"], i["height"] = top, max(320, min(i.get("height", 640), room))


def snap_end(items: list[dict], ph: list[dict]) -> None:
    """Вставка/окно уходит до начала фразы, на которую попадает её конец (подпись не остаётся наверху на пустом фоне)."""
    for w in items:
        if w["kind"] == "number":  # цифра-хук наверху: подпись внизу, место не меняется — не стыкуем
            continue
        cut = next((p for p in ph if p["from"] < w["to"] < p["to"]), None)
        nxt = next((x for x in items if abs(x["from"] - w["to"]) < 0.05), None)
        if cut and not nxt:
            # до начала фразы, если вставка после этого живёт ≥ 1,5 с; иначе — до конца фразы (не схлопывать вставку)
            w["to"] = cut["from"] if cut["from"] - w["from"] >= 1.5 else cut["to"]


def build(*, words_file: str, faces_file: str, out: str, video: str, duration: float, fix: dict[int, str], accent: set[int],
          windows: list[dict], inserts: list[dict], nick: list[dict], end: dict, hook: dict | None = None, doubts: list[str] | None = None,
          music: dict | None = None) -> dict:
    ws = words(Path(words_file), fix)
    ph = phrases(ws, accent, duration)
    faces = json.loads(Path(faces_file).read_text())
    place(ph, faces)
    fit_inserts(inserts, faces)
    snap_end(windows + inserts, ph)
    end = {**end, "from": max(end["from"], round(ws[-1]["end"] + 0.1, 2))}  # финал — после последнего слова
    tops = [f[1] - 0.47 * f[2] for f in faces if f]  # верх лица по секундам; над ним кепка/волосы ≈ 0,11 кадра
    top_y = round(max(0.09, min(0.19, (min(tops) if tops else 0.3) - 0.11)), 3)
    plan = {"video": video, "duration": duration, "top_y": top_y, "phrases": ph, "windows": windows, "inserts": inserts, "nick": nick, "end": end,
            "doubts": doubts or [], **({"hook": hook} if hook else {}), **({"music": music} if music else {})}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    acc = sum(p["accent"] for p in ph)
    print(f"{out}: фраз {len(ph)}, акцентов {acc} ({acc / max(len(ph), 1):.0%}), слов в фразе {sum(len(p['words']) for p in ph) / max(len(ph), 1):.1f}, "
          f"вставок {len(inserts)}, окон {len(windows)}")
    return plan
