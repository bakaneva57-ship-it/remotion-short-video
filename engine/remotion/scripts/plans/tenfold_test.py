"""План ролика «как Тенфолд Марк» (разговорный формат) на клипе IMG_9012 (Пусан, 5.11.2026): подписи по словам, акценты, окна, ник, финал.

Спецификация стиля: knowledge/styles/tenfold.md. Запуск из engine/remotion:  python3 scripts/plans/tenfold_test.py
Вход: public/tenfold-test/IMG_9012-words.json (расшифровка итоговой нарезки). Выход: src/tenfold/tenfold-test.json.
"""
import json
from pathlib import Path

WORDS = Path("public/tenfold-test/IMG_9012-words.json")
OUT = Path("src/tenfold/tenfold-test.json")
VIDEO = "tenfold-test/IMG_9012-final.mp4"
DURATION = 42.4

# Ошибки распознавания → как сказано (индекс слова → текст; несколько слов делят время слова поровну).
FIX = {33: "", 54: "", 55: "", 76: "", 4: "Пусана.", 20: "что всегда", 22: "Корее", 59: "Японии.", 63: "Китае.", 65: "во", 66: "многих азиатских мегаполисах.",
       81: "Москву", 90: "так", 94: "", 99: "в глобале", 116: "Корею", 117: "точкой?"}
DOUBT = {94: "«Пыла конечно, четыре часа» — первое слово не разобрать: в подписи пропущено, спросить пользователя"}
# Слова-акценты (жёлтым, крупнее, отдельной строкой — как «how it / actually» у автора); ≈ 20 % фраз.
ACCENT = {3, 4, 31, 32, 36, 38, 81, 73, 74, 75, 83, 84, 89, 96, 97, 110, 111, 116, 117}
NO_SPLIT_AFTER = {"в", "на", "до", "у", "с", "и", "я", "что", "не", "ни", "по", "как", "во", "это", "мой", "так", "куча", "очень"}


NAMES = ("Пусан", "Коре", "Япони", "Кита", "Москв", "Азиат")  # имена с заглавной, остальное строчными (стиль §2)


def lower(s: str) -> str:
    return s if s.startswith(NAMES) else s[:1].lower() + s[1:]


def words() -> list[dict]:
    raw = json.loads(WORDS.read_text())
    out = []
    for i, w in enumerate(raw):
        text = FIX.get(i, w["text"].strip())
        if not text:
            continue
        parts = text.split()
        a, b = w["startMs"] / 1000, w["endMs"] / 1000
        for k, p in enumerate(parts):
            out.append({"i": i, "text": p, "t": round(a + (b - a) * k / len(parts), 3), "end": round(a + (b - a) * (k + 1) / len(parts), 3)})
    return out


def phrases(ws: list[dict]) -> list[dict]:
    """Фразы по 1–3 слова (медиана рефа — 2): режем на знаке препинания, паузе > 0,25 с, длине > 1,1 с; предлог не висит в конце."""
    out, cur = [], []
    for k, w in enumerate(ws):
        cur.append(w)
        nxt = ws[k + 1] if k + 1 < len(ws) else None
        stop = nxt is None or w["text"][-1] in ".,?!" or (nxt["t"] - w["end"]) > 0.25 or len(cur) >= 4 or (w["end"] - cur[0]["t"]) > 1.2
        if nxt and (nxt["i"] in ACCENT) != (w["i"] in ACCENT) and w["i"] in ACCENT:
            stop = True  # после акцента — новая фраза; перед акцентом белые слова остаются строкой над ним
        if stop and nxt and w["text"].lower() in NO_SPLIT_AFTER and len(cur) < 4:
            stop = False
        if nxt and nxt["i"] in ACCENT and w["i"] not in ACCENT and len(cur) >= 2:
            stop = True  # перед жёлтой строкой — не больше одной-двух белых слов
        if stop and nxt and w["i"] in ACCENT and nxt["i"] in ACCENT and w["text"][-1] not in ".?!" and len(cur) < 5:
            stop = False  # жёлтые слова подряд — одной строкой («аэропорту Пусана», «мой дом»)
        if stop:
            out.append(cur)
            cur = []
    merged: list[list[dict]] = []  # фраза короче 0,35 с не успевает собраться из размытия — склеиваем с соседней (Критик 5.11)
    for p in out:
        short = p[-1]["end"] - p[0]["t"] < 0.4 or merged and merged[-1][-1]["end"] - merged[-1][0]["t"] < 0.4
        if merged and short and len(merged[-1]) + len(p) <= 4 and merged[-1][-1]["text"][-1] not in ".?!":
            merged[-1] = merged[-1] + p
        else:
            merged.append(p)
    out = merged
    res = []
    for n, p in enumerate(out):
        start = p[0]["t"]
        nxt_start = out[n + 1][0]["t"] if n + 1 < len(out) else DURATION
        end = min(nxt_start, p[-1]["end"] + 0.5)  # уход — мгновенно: до следующей фразы или через 0,5 с после последнего слова
        res.append({"from": round(start, 3), "to": round(end, 3), "accent": any(w["i"] in ACCENT for w in p),
                    "words": [{"text": lower(w["text"].rstrip(",") if w is p[-1] else w["text"]), "t": w["t"], "accent": w["i"] in ACCENT}
                              for w in p]})
    return res


# Окна по смыслу речи (секунды итоговой нарезки). Внизу, у груди: лицо вверху (вариант автора «когда сверху нельзя»).
WINDOWS = [
    {"kind": "ticket", "from": 2.65, "to": 6.7, "title": "Автобус из аэропорта"},  # после хука, ≥ 4 с, маршрут картой, без выдуманных цен
    {"kind": "checklist", "from": 10.42, "to": 18.7, "title": "Корея",
     "items": [["понятно", 10.72], ["просто", 11.48], ["эстетично", 12.2], ["удобно", 13.24], ["ни с кем не нужно общаться", 15.6]]},
    {"kind": "compare", "from": 18.7, "to": 26.6, "title": "Где так же удобно?",  # встык с предыдущим и следующим — без мигания
     "rows": [["Япония", 19.52], ["Китай", 20.42], ["Азия", 21.42]], "verdict_at": 25.42, "winner": "Корея"},
    {"kind": "versus", "from": 26.6, "to": 32.4, "title": "Москва или Пусан", "photo": "tenfold-test/card-street.jpg",
     "items": [["Москва — куча народу", 27.78], ["Пусан — всё просто", 29.86]]},
    # 32,45–35,3: окно «4 часа» снято — слово перед «конечно, четыре часа» не разобрано (вопрос пользователю)
    {"kind": "note", "from": 38.0, "to": 42.45, "title": "Заметки",
     "items": [["Сделать Корею точкой?", 38.86], ["Что тут по визам?", 40.6]]},
]
# Ник: справа на уровне глаз, на окнах — слева у плеча (как у автора, «переезжает»).
NICK = [{"from": 0, "side": "right"}, {"from": 9.9, "side": "left"}, {"from": 18.7, "side": "right"}, {"from": 26.0, "side": "left"},
        {"from": 32.4, "side": "right"}]
HOOK = {"text": "Пусан", "from": 0.0, "to": 2.6, "cards": ["tenfold-test/card-street.jpg", "tenfold-test/card-street2.jpg"]}  # смена фото ≤ 2 с, без слоумо  # карточка-видео улицы + посадочный «PUS» кодом (не селфи, не фото > 2 с)
END = {"from": 42.45, "hold": 2.5, "account": "@DADARIA_AI"}  # после «но прикольно» (слово видно), под затемнением — живое видео

FACES = Path("public/tenfold-test/IMG_9012-faces.json")  # по секундам [cx, cy, размер] (scripts/tools/faces_xy.py)


def place(ph: list[dict]) -> None:
    """Место подписи без окна: ниже подбородка. Низ лица ≈ cy + 0,47·размер (сверено с Apple Vision 5.11); центр строки — на
    0,05 ниже, но не выше 70,5 % (как у рефа 68–70 %) и не ниже 80 % (поле Instagram)."""
    faces = json.loads(FACES.read_text())
    for p in ph:
        secs = [faces[s] for s in range(int(p["from"]), int(p["to"]) + 1) if s < len(faces) and faces[s]]
        chin = max((f[1] + 0.47 * f[2] for f in secs), default=0.6)
        p["y"] = round(min(0.80, max(0.705, chin + 0.06 + (0.05 if p["accent"] else 0))), 3)


def snap_windows(ph: list[dict]) -> None:
    """Окно открывается за 0,3 с до первого пункта (не пустая оболочка), соседнее окно тянется встык; окно уходит не посреди фразы
    (иначе подпись, вставшая наверх под окно, остаётся на вывеске — Критик 5.11, 32,6 с)."""
    for k, w in enumerate(WINDOWS):
        first = (w.get("items") or w.get("rows") or [[None, None]])[0][1]
        if first is not None and w["kind"] != "ticket":
            new = round(first - 0.3, 2)
            if k and abs(WINDOWS[k - 1]["to"] - w["from"]) < 0.05:
                WINDOWS[k - 1]["to"] = new
            w["from"] = new
    for w in WINDOWS:
        cut = next((p for p in ph if p["from"] < w["to"] < p["to"]), None)
        nxt = next((x for x in WINDOWS if abs(x["from"] - w["to"]) < 0.05), None)
        if cut and not nxt:
            w["to"] = cut["from"]  # окно уходит ДО фразы: она встаёт на грудь, а не остаётся наверху на вывеске


if __name__ == "__main__":
    ws = words()
    ph = phrases(ws)
    place(ph)
    snap_windows(ph)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    plan = {"video": VIDEO, "duration": DURATION, "phrases": ph, "windows": WINDOWS, "nick": NICK, "hook": HOOK, "end": END,
            "doubts": list(DOUBT.values())}
    OUT.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    acc = sum(p["accent"] for p in ph)
    print(f"{OUT}: фраз {len(ph)}, акцентов {acc} ({acc / len(ph):.0%}), слов в фразе {sum(len(p['words']) for p in ph) / len(ph):.1f}")
    for p in ph:
        print(f"{p['from']:6.2f}–{p['to']:6.2f} " + " ".join(("*" + w["text"].upper() + "*") if w["accent"] else w["text"] for w in p["words"]))
