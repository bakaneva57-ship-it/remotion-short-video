"""Общие инструменты планов монтажа «как Ната» (src/nata/kit.tsx): пересчёт времени после дорезки пауз и проверка по чек-листу.

Чек-лист: knowledge/rules/checklist.md. Проверка запускается при сборке плана и печатает нарушения; план с нарушениями не пишется.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

PUBLIC = Path("public")
MIN_INSERT_SEC = 4.0  # вставка и окно не короче: «видео-вставки 4–5 с минимум» (пользователь 28.10.2026; было 3 с, montage-rules п. 7)
MIN_ITEM_SEC = 3.5  # каждый кадр внутри вставки (видео, интерфейс, пара) не меньше, без исключений: «вставки МИНИМУМ 3–4 с» (29.10.2026)
MIN_WIN_W = 480  # окно рядом с говорящей не уже, px: «вставки очень маленькие» (29.10.2026)
TEXT_MARGIN = 12  # запас до лица для текста, px (запас окон больше: они крупнее)
FACE_MARGIN = 14  # окно не ближе к лицу, px: «ничего не должно залезать на лицо» (29.10.2026)
MIN_SPEAKER_SEC = 1.5  # (с plan["noSettle"]: 3 с, SPEAKER_GAP_NEW)  # говорящий между вставками либо не появляется, либо не короче (без «мигания»)
MAX_PHOTO_SEC = 2.05  # фото без смены картинки
MAX_SPEAKER_SEC = 7.5  # говорящий без вставок и окон подряд (предупреждение)
FREEZE_TOL = 0.12
MAX_LINES = 3  # строк подписи одновременно
SPEAKER_GAP_NEW = 3.0  # новые правила 29.10 (вечер): «на секунду промелькнул… так не делать»: между вставками говорящий ≥3 с или не появляется
PAPER_BGS = ["cream", "sky", "grid", "peach", "dark"]  # фоны полноэкранных вставок по кругу
MAX_ABSENT_SEC = 5.05  # говорящей нет в кадре (вставка на весь экран) не дольше: «человек в кадре минимум каждые 5 с» (29.10.2026)
TITLE_BOTTOM = 340  # низ заголовка хука; текст фразы под ним


def remap(segments: list[list[float]]):
    """Время старой нарезки → время после tighten_pauses.py (куски [начало, конец] старого файла)."""
    starts, acc = [], 0.0
    for a, b in segments:
        starts.append(acc)
        acc += b - a

    def f(t: float) -> float:
        for (a, b), s in zip(segments, starts):
            if t <= b:
                return round(s + max(0.0, t - a), 3)
        return round(acc, 3)

    return f, round(acc, 3)


def unmap(segments: list[list[float]]):
    """Время итогового ролика (после дорезки) → время нарезки (обратное к remap)."""
    def g(t: float) -> float:
        acc = 0.0
        for a, b in segments:
            if t <= acc + (b - a):
                return round(a + (t - acc), 3)
            acc += b - a
        return round(segments[-1][1], 3)

    return g


def finish(plan: dict, segments: list[list[float]], tail: float, out: str) -> None:
    """Время плана в секундах нарезки → итоговый ролик; хвост с концовкой; проверка и запись."""
    f, total = remap(segments)
    plan = remap_plan(plan, f)
    plan["end"] = round(total + tail, 3)
    plan["phrases"][-1]["to"] = plan["end"]
    last = max(plan["inserts"], key=lambda i: i["from"])
    last["to"] = plan["end"]
    write(plan, out)


def remap_plan(plan: dict, f) -> dict:
    keys = {"from", "to", "at", "strike", "end"}

    def walk(x):
        if isinstance(x, dict):
            return {k: (f(v) if k in keys and isinstance(v, (int, float)) else walk(v)) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        return x

    return walk(plan)


_dur_cache: dict[str, float] = {}


def duration(src: str) -> float:
    if src not in _dur_cache:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(PUBLIC / src)],
                             capture_output=True, text=True, check=True).stdout
        _dur_cache[src] = float(out)
    return _dur_cache[src]


def _face_span(plan: dict, a: float, b: float, margin: float = FACE_MARGIN):
    """Охват лица за время a–b (px, с учётом наезда и запаса): left, right, top, bottom; None, если лица нет."""
    faces = json.loads(Path(plan["faces"]).read_text())
    box = None
    for k in range(int(a * 2), int(b * 2) + 2):
        f = faces[k] if k < len(faces) else None
        if not f:
            continue
        scale = next((p["scale"] for p in plan["punches"] if p["from"] <= k / 2 <= p["to"]), 1.0)
        half = f[2] * 1920 / 2 * scale + margin
        cur = (f[0] * 1080 - half * 0.8, f[0] * 1080 + half * 0.8, f[1] * 1920 - half, f[1] * 1920 + half)
        box = cur if box is None else (min(box[0], cur[0]), max(box[1], cur[1]), min(box[2], cur[2]), max(box[3], cur[3]))
    return box


def _text_bottom(ph: dict) -> float:
    top = ph.get("top", 250)
    return top + 72 * len(ph["plates"]) + 125 * len((ph.get("accent") or {}).get("lines", [])) + 20


def noset(plan: dict) -> bool:
    return bool(plan.get("noSettle"))


def _text_hits(plan: dict, ph: dict, top: float) -> bool:
    faces = json.loads(Path(plan["faces"]).read_text())
    bottom = top + 72 * len(ph["plates"]) + 125 * len((ph.get("accent") or {}).get("lines", [])) + 20
    for k in range(int(ph["from"] * 2) + 1, int(ph["to"] * 2) + 1):
        f = faces[k] if k < len(faces) else None
        if not f:
            continue
        scale = next((p["scale"] for p in plan["punches"] if p["from"] <= k / 2 <= p["to"]), 1.0)
        cy, half = f[1] * 1920, f[2] * 1920 / 2 * scale + TEXT_MARGIN
        if top < cy + half and cy - half < bottom:
            return True
    return False


def auto_layout(plan: dict) -> None:
    """Окна с ключом auto сами выбирают место рядом с говорящей, не задевая лицо за всё время показа (29.10.2026).
    Кандидаты: под лицом (текст тогда внизу или вверху), справа и слева от лица; берётся самый крупный.
    spec: ar (ширина/высота), max_w, max_h."""
    t = plan.get("title")
    for ph in plan["phrases"]:
        ph.pop("top", None)
        if t and ph["from"] < t["to"] and t["from"] < ph["to"]:
            ph["top"] = TITLE_BOTTOM
    for w in plan["windows"]:
        spec = w.pop("auto", None)
        if spec is None:
            continue
        w["_ar"] = spec.get("ar", 16 / 9)
        ar, max_w, max_h = spec.get("ar", 16 / 9), spec.get("max_w", 720), spec.get("max_h", 520)
        if spec.get("center"):  # «ставить в центр» (пользователь 31.10.2026): по центру кадра, но не на лицо (ниже подбородка)
            fl0, fr0, ft0, fb0 = _face_span(plan, w["from"], w["to"]) or (400, 680, 600, 900)
            cw = spec.get("cw", 660)
            ch = cw / ar
            ctop = max(round(fb0 + 8), 760)
            if ctop + ch > 1500:
                ch = 1500 - ctop
                cw = ch * ar
            if ch >= 260:
                w["box"] = {"left": round((1080 - cw) / 2), "top": ctop, "width": round(cw), "height": round(ch)}
                w["text"] = "paper" if ctop + ch > 1150 else "body"
                continue
            # она низко/близко к камере: по центру места нет, дальше обычный поиск (над головой, сбоку)
        fl, fr, ft, fb = _face_span(plan, w["from"], w["to"]) or (400, 680, 600, 900)
        over = [ph for ph in plan["phrases"] if ph["from"] < w["to"] - 0.3 and w["from"] + 0.3 < ph["to"]]
        tb = max([_text_bottom(ph) for ph in over] or [0])
        # текст вверху допустим, только если над лицом есть место за всё время фраз
        ft_all = min([(_face_span(plan, ph["from"], ph["to"], TEXT_MARGIN) or (0, 0, 9999, 0))[2] for ph in over] or [ft])
        cands = []  # (площадь, box, где текст)
        for text, room in (("body", 1130 - fb - 8), ("paper", 1500 - fb - 8 if ft_all > tb else 0)):
            h = min(room, max_h, max_w / ar)
            if h * ar >= spec.get("min_w", MIN_WIN_W):
                cands.append((h * h * ar * (1 if text == "body" else 0.5), {"left": round((1080 - h * ar) / 2), "top": round(fb + 8), "width": round(h * ar), "height": round(h)}, text))
        top_room = ft - 10 - 140  # над лицом: свободное место сверху (29.10.2026: «много пространства сверху, не пихать в центр»)
        h = min(top_room, max_h, max_w / ar)
        if h * ar >= spec.get("min_w", MIN_WIN_W):
            cands.append((h * h * ar * 0.9, {"left": round((1080 - h * ar) / 2), "top": 140, "width": round(h * ar), "height": round(h)}, "body"))
        for left, right in ((fr + 20, 1050), (30, fl - 20)):  # справа и слева от лица, у плеча
            wd = min(right - left, max_w, max_h * ar)
            if wd >= spec.get("min_w", MIN_WIN_W):
                top = max(150, round(ft)) if left > 500 else 150
                h = wd / ar
                cands.append((wd * h, {"left": round(left if left > 500 else left), "top": top, "width": round(wd), "height": round(h)}, "body"))
        if not cands:
            w["_paper"] = True  # места рядом нет: вставка на весь экран на другом фоне
            continue
        _, w["box"], w["text"] = max(cands, key=lambda c: c[0])


def windows_to_paper(plan: dict) -> None:
    """Окно, которому рядом с говорящей нет места нужного размера, становится вставкой на весь экран."""
    keep = []
    for w in plan["windows"]:
        if not w.pop("_paper", False):
            keep.append(w)
            continue
        item = {"at": w["from"]}
        if w.get("sfx"):
            item["sfx"] = w["sfx"]
        if w.get("ui"):
            item.update({"card": "ui", "ui": w["ui"], "wide": True})
        elif w.get("src"):
            item.update({"src": w["src"], "video": True, "wide": (w.get("_ar", 16 / 9) > 1)})
            if w.get("loopFrames"):
                item["loopFrames"] = w["loopFrames"]
        else:
            keep.append(w)
            continue
        plan["inserts"].append({"from": w["from"], "to": w["to"], "layout": "single", "items": [item]})
    plan["windows"] = keep
    plan["inserts"].sort(key=lambda i: i["from"])
    if plan.get("noSettle"):  # окно стало вставкой на весь экран рядом с другой: между ними говорящая ≥ 3 с (иначе «мигание»)
        fixed = []
        for ins in plan["inserts"]:
            if fixed and 0.15 < ins["from"] - fixed[-1]["to"] < SPEAKER_GAP_NEW:
                shift = fixed[-1]["to"] + SPEAKER_GAP_NEW - ins["from"]
                ins["from"] = round(ins["from"] + shift, 3)
                for it in ins["items"]:
                    it["at"] = round(it["at"] + shift, 3)
                if ins["to"] - ins["from"] < MIN_INSERT_SEC:
                    continue  # места не осталось: вставку пропускаем
            fixed.append(ins)
        plan["inserts"] = fixed
    if plan.get("noSettle"):
        for k, i in enumerate(plan["inserts"]):
            i.setdefault("bg", PAPER_BGS[k % len(PAPER_BGS)])


def split_plates(plan: dict, words_file: str, max_words: int = 4, max_chars: int = 24) -> None:
    """Длинные плашки режем на строки до max_words слов и max_chars знаков: «слишком длинное предложение, макс 4 слова на строку»
    (29.10.2026). Время новой строки берём по слову из расшифровки (то же время, что у плана: нарезка)."""
    words = [(w["startMs"] / 1000, w["text"].strip().lower()) for w in json.loads(Path(words_file).read_text())]
    for ph in plan["phrases"]:
        out = []
        for k, pl in enumerate(ph["plates"]):
            toks = pl["text"].split()
            nxt = ph["plates"][k + 1]["at"] if k + 1 < len(ph["plates"]) else ph["to"]
            # сколько строк нужно, потом делим по словам поровну
            n = 1
            while True:
                size = -(-len(toks) // n)
                chunks = [toks[i:i + size] for i in range(0, len(toks), size)]
                if size <= max_words and all(len(" ".join(c)) <= max_chars for c in chunks):
                    break
                n += 1
                if n > len(toks):
                    chunks = [[t] for t in toks]
                    break
            cand = [(t, w) for t, w in words if pl["at"] - 0.05 <= t < nxt]
            pos = 0
            for ci, ch in enumerate(chunks):
                at = pl["at"]
                if ci:
                    if len(cand) >= len(toks):
                        at = cand[pos][0]
                    else:
                        at = pl["at"] + (nxt - pl["at"]) * pos / max(1, len(toks))
                d = {"text": " ".join(ch), "at": round(at, 3)}
                if pl.get("white"):
                    d["white"] = True
                if ci == 0 and pl.get("strike") is not None:
                    d["strike"] = pl["strike"]
                out.append(d)
                pos += len(ch)
        # белая/оранжевая смена по порядку, как лесенка у Наты
        for i, d in enumerate(out):
            if i % 2:
                d["white"] = True
            else:
                d.pop("white", None)
        ph["plates"] = out
    # не больше 3 строк текста сразу («6 столбцов не делаем, только 3», 29.10.2026): длинную фразу делим на последовательные
    capped = []
    for ph in plan["phrases"]:
        pls = ph["plates"]
        if len(pls) <= MAX_LINES:
            capped.append(ph)
            continue
        groups = [pls[i:i + MAX_LINES] for i in range(0, len(pls), MAX_LINES)]
        if len(groups[-1]) == 1 and len(groups) > 1:  # одинокая последняя строка: перекинуть из предыдущей
            groups[-1].insert(0, groups[-2].pop())
        for gi, g in enumerate(groups):
            end = groups[gi + 1][0]["at"] - 0.04 if gi + 1 < len(groups) else ph["to"]
            d = {"from": g[0]["at"] if gi else ph["from"], "to": round(end, 3), "place": ph["place"], "plates": g}
            if gi == len(groups) - 1 and ph.get("accent"):
                d["accent"] = ph["accent"]
            capped.append(d)
    plan["phrases"] = capped


def lift_inserts(plan: dict) -> None:
    """Текст не заходит на вставку (29.10.2026, говорила много раз): подпись внизу → вставку поднимаем выше 1170 px;
    подпись вверху не ниже начала вставки (560 / подписи пары 570), иначе тоже вниз + подъём."""
    for i in plan["inserts"]:
        i.pop("lift", None)
    for ph in plan["phrases"]:
        over = [i for i in plan["inserts"] if i["from"] < ph["to"] - 0.05 and ph["from"] + 0.05 < i["to"] and i["layout"] != "split"]
        if not over:
            continue
        if ph["place"] == "paper" and _text_bottom(ph) > 540 - (0 if ph.get("top") is None else 0):
            if not plan.get("faces") or not _text_hits(plan, ph, 1180):
                ph["place"] = "body"
        if ph["place"] == "body":
            for i in over:
                i["lift"] = True


def auto_place(plan: dict) -> None:
    """Фраза, которая идёт поверх вставки на весь экран, ставится вверху (над карточкой), иначе на груди."""
    for ph in plan["phrases"]:
        mid = (ph["from"] + ph["to"]) / 2
        # фраза хоть частично поверх вставки → над карточкой, иначе ляжет на текст внутри вставки (29.10.2026: «текст на тексте»)
        # окна рядом с говорящей стоят под лицом, где обычно «грудь»: текст над ними тоже вверху (29.10.2026)
        on_paper = any(i["from"] < ph["to"] - 0.3 and ph["from"] + 0.3 < i["to"] for i in plan["inserts"])
        # окно с text="body": текст под окном; с text="paper" (или без auto): над лицом
        over = [w for w in plan["windows"] if w["from"] < ph["to"] - 0.3 and ph["from"] + 0.3 < w["to"]]
        if over and any(w.get("text", "body") == "paper" for w in over):
            on_paper = True
        ph["place"] = "paper" if on_paper else "body"
        # на груди текст попадает на лицо (она наклонилась к камере) → вверх, если там чисто (29.10.2026)
        if not on_paper and plan.get("faces") and _text_hits(plan, ph, 1180) and not _text_hits(plan, ph, 250):
            ph["place"] = "paper"
        elif not on_paper and plan.get("faces") and _text_hits(plan, ph, 1180) and _text_hits(plan, ph, 250) and not _text_hits(plan, ph, 212):
            ph["place"] = "paper"
            ph["top"] = 212  # она наклонилась к камере: единственное свободное место наверху, чуть выше обычного
        elif on_paper and plan.get("faces") and noset(plan) and _text_hits(plan, ph, ph.get("top", 250)) and not _text_hits(plan, ph, 1180):
            ph["place"] = "body"  # вверху лицо мешает, а внизу свободно (текст ляжет на нижний край вставки)


def check(plan: dict) -> list[str]:
    problems: list[str] = []
    ins = sorted(plan["inserts"], key=lambda i: i["from"])
    # склеиваем вставки встык в блоки бумаги
    blocks: list[list[float]] = []
    for i in ins:
        if blocks and i["from"] - blocks[-1][1] < 0.15:
            blocks[-1][1] = max(blocks[-1][1], i["to"])
        else:
            blocks.append([i["from"], i["to"]])
    for a, b in blocks:
        if b - a < plan.get("minInsert", MIN_INSERT_SEC) - 0.02:
            problems.append(f"вставка {a:.2f}–{b:.2f}: {b - a:.2f} с < {plan.get('minInsert', MIN_INSERT_SEC)} с")
    for w in plan["windows"]:
        if w.get("_small"):
            problems.append(f"окно {w.get('src') or w.get('card') or 'ui'} {w['from']:.2f}: рядом с лицом нет места нужного размера")
        if w["to"] - w["from"] < plan.get("minInsert", MIN_INSERT_SEC) - 0.02 and not w.get("hook"):
            problems.append(f"окно {w['from']:.2f}–{w['to']:.2f}: {w['to'] - w['from']:.2f} с < {MIN_INSERT_SEC} с")
        if w.get("src") and not w.get("loopFrames"):
            d = duration(w["src"])
            if w["to"] - w["from"] > d + FREEZE_TOL:
                problems.append(f"окно {w['src']}: показ {w['to'] - w['from']:.2f} с, клип {d:.2f} с (застынет)")
    # мигание говорящего между блоками
    for (a1, b1), (a2, b2) in zip(blocks, blocks[1:]):
        gap = a2 - b1
        if 0 < gap < (SPEAKER_GAP_NEW if plan.get("noSettle") else MIN_SPEAKER_SEC):
            problems.append(f"мигание: говорящий {b1:.2f}–{a2:.2f} ({gap:.2f} с) между вставками")
    # длительность клипов и фото внутри вставок
    for i in ins:
        items = sorted(i["items"], key=lambda x: x["at"])
        for k, it in enumerate(items):
            # в паре и веере карточка остаётся до конца вставки, в смене уходит, когда входит следующая
            end = items[k + 1]["at"] if k + 1 < len(items) and i["layout"] not in ("pair", "fan") else i["to"]
            shown = end - it["at"]
            # фото подчиняются своему правилу (≤ 2 с, дальше смена), остальное держится ≥ MIN_ITEM_SEC
            if shown < min(MIN_ITEM_SEC, plan.get("minInsert", MIN_INSERT_SEC)) - 0.02 and it.get("card") != "account" and (it.get("video") or it.get("card")):
                problems.append(f"{it.get('src') or it.get('card')} в {it['at']:.2f}: показ {shown:.2f} с < {MIN_ITEM_SEC} с")
            if it.get("card"):
                continue
            if it.get("video") and not it.get("loopFrames"):
                d = duration(it["src"])
                if shown > d + FREEZE_TOL:
                    problems.append(f"{it['src']}: показ {shown:.2f} с, клип {d:.2f} с (застынет)")
            if not it.get("video") and i["layout"] != "fan" and shown > MAX_PHOTO_SEC:
                problems.append(f"фото {it['src']}: {shown:.2f} с без смены > 2 с")
        if i["layout"] == "fan":
            last = items[-1]["at"]
            if i["to"] - last > MAX_PHOTO_SEC + 0.6:
                problems.append(f"веер {i['from']:.2f}: последняя карточка {i['to'] - last:.2f} с")
    # повторы
    seen: dict[str, float] = {}
    for i in ins:
        for it in i["items"]:
            if it.get("src"):
                if it["src"] in seen:
                    problems.append(f"повтор {it['src']}: {seen[it['src']]:.2f} и {it['at']:.2f}")
                seen[it["src"]] = it["at"]
    for w in plan["windows"]:
        if w.get("src"):
            if w["src"] in seen:
                problems.append(f"повтор {w['src']}")
            seen[w["src"]] = w["from"]
    # один тип вставки дважды подряд утомляет: две интерфейсные «оболочки» подряд нельзя (29.10.2026)
    kinds = ["ui" if all(it.get("card") == "ui" for it in i["items"]) else "other" for i in ins]
    for (k1, i1), (k2, i2) in zip(zip(kinds, ins), list(zip(kinds, ins))[1:]):
        if k1 == k2 == "ui":
            problems.append(f"две интерфейсные вставки подряд: {i1['from']:.2f} и {i2['from']:.2f}, смешать с мемом/стоком/реальным скрином")
    for a, b in blocks:
        if b - a > MAX_ABSENT_SEC:
            problems.append(f"говорящей нет {a:.2f}–{b:.2f} ({b - a:.1f} с > 5 с): часть вставок перенести в окна рядом с ней")
    wins = sorted(plan["windows"], key=lambda w: w["from"])
    for w1, w2 in zip(wins, wins[1:]):
        b1, b2 = w1["box"], w2["box"]
        if w2["from"] < w1["to"] - 0.05 and b1["left"] < b2["left"] + b2["width"] and b2["left"] < b1["left"] + b1["width"] and b1["top"] < b2["top"] + b2["height"] and b2["top"] < b1["top"] + b1["height"]:
            problems.append(f"окна {w1['from']:.2f} и {w2['from']:.2f} друг на друге")
    problems += face_problems(plan)
    # говорящий подряд без вставок и окон
    covered = sorted([(b[0], b[1]) for b in blocks] + [(w["from"], w["to"]) for w in plan["windows"]])
    cursor = 0.0
    for a, b in covered:
        if a - cursor > plan.get("maxGap", MAX_SPEAKER_SEC + 1.0 if plan.get("noSettle") else MAX_SPEAKER_SEC):
            problems.append(f"говорящий без вставок {cursor:.2f}–{a:.2f} ({a - cursor:.1f} с)")
        cursor = max(cursor, b)
    if plan["end"] - cursor > plan.get("maxGap", MAX_SPEAKER_SEC + 1.0 if plan.get("noSettle") else MAX_SPEAKER_SEC) + 1.5:
        problems.append(f"говорящий без вставок {cursor:.2f}–конец")
    return problems


def face_problems(plan: dict) -> list[str]:
    """Окна не заходят на лицо. plan["faces"]: лица итогового ролика (scratchpad faces_xy.py, 2 кадра/с: [x, y, h] доли кадра)."""
    if not plan.get("faces"):
        return ["нет plan['faces']: не проверить, что окна не на лице"]
    faces = json.loads(Path(plan["faces"]).read_text())
    out = []
    for w in plan["windows"]:
        b = w["box"]
        for k in range(int(w["from"] * 2), int(w["to"] * 2) + 1):
            f = faces[k] if k < len(faces) else None
            if not f:
                continue
            scale = next((p["scale"] for p in plan["punches"] if p["from"] <= k / 2 <= p["to"]), 1.0)
            cx, cy, half = f[0] * 1080, f[1] * 1920, f[2] * 1920 / 2 * scale + FACE_MARGIN
            if b["left"] < cx + half * 0.8 and cx - half * 0.8 < b["left"] + b["width"] and b["top"] < cy + half and cy - half < b["top"] + b["height"]:
                out.append(f"окно {w.get('src') or w.get('card')} {w['from']:.2f}: на лице в {k / 2:.1f} с")
                break
    out += text_face_problems(plan, faces)
    return out


def text_face_problems(plan: dict, faces: list) -> list[str]:
    """Подписи и курсив не на лице (с учётом наезда): «опять текст на лице… говорила раз 10» (29.10.2026).
    Блок текста: на груди от 1180 вниз, над карточкой от 250 вниз; высота ≈ 72 px на плашку + 125 px на строку курсива."""
    out = []
    covered = [(i["from"], i["to"]) for i in plan["inserts"]]
    for ph in plan["phrases"]:
        top = ph.get("top") or (1180 if ph["place"] == "body" else 250)
        bottom = top + 72 * len(ph["plates"]) + 125 * len((ph.get("accent") or {}).get("lines", [])) + 20
        for k in range(int(ph["from"] * 2) + 1, int(ph["to"] * 2) + 1):
            t = k / 2
            f = faces[k] if k < len(faces) else None
            if not f or any(a <= t <= b for a, b in covered):
                continue
            scale = next((p["scale"] for p in plan["punches"] if p["from"] <= t <= p["to"]), 1.0)
            cy, half = f[1] * 1920, f[2] * 1920 / 2 * scale + TEXT_MARGIN
            if top < cy + half and cy - half < bottom:
                out.append(f"текст «{(ph['plates'] or [{'text': ph['accent']['lines'][0]}])[0]['text']}» {ph['from']:.2f}: на лице в {t:.1f} с")
                break
    return out


def fit_lengths(plan: dict) -> None:
    """После дорезки пауз окна и вставки становятся короче: дотягиваем конец до MIN_INSERT_SEC,
    если следующий блок не мешает (иначе проверка сообщит)."""
    target = plan.get("minInsert", MIN_INSERT_SEC) + 0.05
    for w in plan["windows"]:
        if w["to"] - w["from"] < target and not w.get("hook"):
            w["to"] = round(w["from"] + target, 3)
    if plan.get("noSettle"):  # окна подряд друг на друга: следующее начинается, когда прошлое ушло
        wins = sorted(plan["windows"], key=lambda w: w["from"])
        for w1, w2 in zip(wins, wins[1:]):
            b1, b2 = w1["box"], w2["box"]
            if w1["to"] > w2["from"] + 0.05 and w2["from"] > w1["from"] + 1.0:
                if b1["left"] < b2["left"] + b2["width"] and b2["left"] < b1["left"] + b1["width"] and b1["top"] < b2["top"] + b2["height"] and b2["top"] < b1["top"] + b1["height"] or w1["box"]["width"] == 1 or w2["box"]["width"] == 1:
                    shift = w1["to"] + 0.05 - w2["from"]
                    w2["from"] = round(w2["from"] + shift, 3)
                    w2["to"] = round(max(w2["to"], w2["from"] + target), 3)
    ins = sorted(plan["inserts"], key=lambda i: i["from"])
    k = 0
    while k < len(ins):
        j = k
        while j + 1 < len(ins) and ins[j + 1]["from"] - ins[j]["to"] < 0.15:
            j += 1
        a, b = ins[k]["from"], ins[j]["to"]
        nxt = ins[j + 1]["from"] if j + 1 < len(ins) else plan["end"]
        if b - a < target:
            new_end = a + target
            if nxt - new_end < MIN_SPEAKER_SEC:  # не оставлять мигание: дотянуть до следующей вставки
                new_end = nxt if nxt - a < 6 else new_end
            ins[j]["to"] = round(min(new_end, plan["end"]), 3)
        k = j + 1


def write(plan: dict, out: str) -> None:
    plan.pop("music", None)  # 29.10.2026: «давай везде отовсюду музыку уберём», пользователь накладывает сама
    fit_lengths(plan)
    auto_layout(plan)
    windows_to_paper(plan)
    fit_lengths(plan)
    auto_place(plan)
    if plan.get("noSettle"):
        lift_inserts(plan)
    problems = check(plan)
    if problems and os.environ.get("DBG"):
        for ph in plan["phrases"]:
            print("PH", ph["from"], ph["to"], ph["place"], ph.get("top"))
        for w in plan["windows"]:
            print("W", w["from"], w["to"], w.get("text"), w["box"])
    if problems:
        print("НАРУШЕНИЯ ЧЕК-ЛИСТА:")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)
    for w in plan["windows"]:
        w.pop("_ar", None)
    Path(out).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{out}: проверка пройдена ({len(plan['inserts'])} вставок, {len(plan['windows'])} окон)")
