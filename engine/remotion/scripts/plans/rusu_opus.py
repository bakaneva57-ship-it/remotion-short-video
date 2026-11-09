"""План «Лайфхак Opus 5.5» в стиле «Русу + Тимочко» (проба 08.11.2026). Запуск из engine/remotion:
python3 scripts/plans/rusu_opus.py → src/rusu/rusu-opus.json. Стиль: knowledge/styles/rusu-timochko.md (смена плана ≈ 1 с, подпись 1–3 слова
в середине, чёрные карточки, вставки на весь экран 1–2 с, окна-скрины 1–3 с). Старый Tenfold-Opus не трогаем.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tenfold_lib import words, clean  # noqa: E402

M = "opus-lifehack"
L = "assets/library"
FIX = {13: "Opus", 14: "5.5,", 37: "переходы,", 38: "", 46: "своего", 47: "Claude,"}
ACCENT = {5, 6, 21, 22, 27, 35, 47, 92, 102}  # слова-акценты (жёлтые)

# чёрные карточки: слово/фраза между кадрами с человеком
S = "assets/stock"
CARDS = [  # слово крупно на стоковом кадре по смыслу (не чёрные карточки: «чёрный шаблонно», 08.11)
    (1.6, 2.6, "ЗА МИНУТУ", f"{S}/video/time-spiral.mp4"), (7.5, 8.6, "ЛЮБОЙ РОЛИК", f"{S}/video/singer.mp4"),
    (17.0, 18.1, "СВОЯ СИСТЕМА", f"{S}/coding.jpg"), (26.4, 27.4, "ДЛЯ ВАС", f"{S}/woman.jpg"),
    (33.3, 34.5, "ЧИТАЙТЕ ОПИСАНИЕ", f"{S}/algorithm.jpg"), (36.4, 37.6, "НЕВЕРОЯТНО ЛЕГКО", f"{S}/hope.jpg")]
# вставки из жизни / экранов на весь экран (смысл слова)
FULLS = [
    {"from": 6.3, "to": 7.5, "src": f"{L}/жизнь-быт-путешествия/039-девушка-в-кафе-говорит.mp4", "at": 1.0, "why": "копировать любой ролик: блогер снимает себя"},
    {"from": 9.4, "to": 10.9, "src": f"{M}/ref-tenfold.mp4", "at": 5.5, "crop": True, "why": "«вот этот ролик» — сам ролик"},
    {"from": 14.4, "to": 15.6, "src": f"{L}/экран-монтаж-звук/040-капкат-таймлайн-крупно.mp4", "at": 2.0, "zoom": 1.3, "nocap": True, "why": "монтаж"},
    {"from": 27.6, "to": 28.8, "src": f"{L}/жизнь-быт-путешествия/113-съёмка-камера-на-ручной.mp4", "at": 2.0, "why": "огромное количество контента: съёмка"},
    {"from": 32.2, "to": 33.3, "src": f"{L}/жизнь-работа-за-ноутом/057-ноут-галерея-персонажей.mp4", "at": 1.0, "why": "получить результат: варианты на ноуте"},
]
# окна-скриншоты со скруглёнными углами (низ кадра, не на лицо)
WINDOWS = [
    {"from": 11.4, "to": 12.9, "src": f"{M}/patterns-crop.png", "w": 700, "h": 400, "why": "шрифты, слои"},
    {"from": 18.2, "to": 19.6, "src": f"{M}/studio-layers.png", "w": 700, "h": 440, "why": "своя система"},
    {"from": 23.7, "to": 24.9, "src": f"{M}/live-kurchanov.mp4", "video": True, "at": 12.0, "zoom": 1.35, "w": 760, "h": 560, "why": "другие ролики"},
    {"from": 24.9, "to": 26.1, "src": f"{L}/жизнь-работа-за-ноутом/058-ноут-печатаю-клавиатура.mp4", "video": True, "at": 3.0, "w": 760, "h": 560, "why": "могу сделать для вас: работа за ноутом"},
    {"from": 30.8, "to": 32.1, "src": f"{M}/upload-crop.png", "w": 600, "h": 410, "why": "загрузить в нейронку"},
]
ZOOMS = [1.0, 1.4, 1.15, 1.6, 1.25, 1.75, 1.08, 1.35, 1.9, 1.2, 1.5, 1.0]
DX = [0, -0.06, 0.05, 0.0, 0.07, -0.05, 0.0, 0.06, -0.07, 0.0]  # сдвиг точки зума: ракурс «слева/справа»


def groups(ws):
    out, cur = [], []
    for k, w in enumerate(ws):
        lim = 3 if len(out) % 3 == 2 else 2
        cur.append(w)
        nxt = ws[k + 1] if k + 1 < len(ws) else None
        punct = w["text"][-1] in ".,?!—"
        gap = nxt and nxt["t"] - w["end"] > 0.25
        if nxt is None or len(cur) >= lim or (len(cur) >= 2 and (punct or gap)) or (len(cur) == 1 and gap):
            out.append(cur); cur = []
    return out


def main():
    base = Path("public") / M
    ws = words(base / "IMG_9633-words.json", FIX)
    gs = groups(ws)
    caps = []
    for n, g in enumerate(gs):
        a = g[0]["t"]
        nxt = gs[n + 1][0]["t"] if n + 1 < len(gs) else g[-1]["end"] + 0.4
        b = min(nxt, a + 1.1)
        if any(c[0] <= (a + b) / 2 < c[1] for c in CARDS):  # на карточке — её слово, подписи нет
            continue
        caps.append({"from": round(a, 3), "to": round(max(b, a + 0.45), 3),
                     "words": [{"text": clean(w["text"]).upper(), "accent": (w["i"] in ACCENT) or (n % 2 == 0 and w is g[-1] and len(g) > 1)} for w in g]})
    # смена плана: каждые ≥ 0.85 с на начале фразы; окна — только умеренный зум (лицо выше окна)
    duration = round(min(38.7, ws[-1]["end"] + 0.15), 2)
    starts = sorted({c["from"] for c in caps})
    cuts, last = [0.0], 0.0
    for s in starts:
        if s - last >= 0.72:
            cuts.append(s); last = s
    shots = []
    for k, a in enumerate(cuts):
        b = cuts[k + 1] if k + 1 < len(cuts) else duration
        z = ZOOMS[k % len(ZOOMS)]
        if any(w["from"] < b and w["to"] > a for w in WINDOWS):
            z = min(z, 1.15)
        shots.append({"from": a, "to": round(b, 3), "zoom": z, "dx": DX[k % len(DX)]})
    plan = {"video": f"{M}/IMG_9633-grade.mp4", "duration": duration, "anchor": [0.49, 0.39], "shots": shots, "captions": caps,
            "cards": [{"from": a, "to": b, "text": t, "src": src, "video": src.endswith(".mp4")} for a, b, t, src in CARDS], "fulls": FULLS, "windows": WINDOWS,
            "music": {"src": "assets/music/hip-hop-02.mp3", "volume": 0.08}, "end": {"from": round(duration - 0.3, 2)}}
    out = Path("src/rusu/rusu-opus.json")
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    n_planes = len(shots) + len(CARDS) + len(FULLS)  # смены плана: кадры человека + карточки + вставки
    print(f"{out}: подписей {len(caps)} ({len(caps) / duration * 10:.1f} на 10 с), слов в подписи {sum(len(c['words']) for c in caps) / len(caps):.1f}, "
          f"кадров человека {len(shots)}, карточек {len(CARDS)}, вставок {len(FULLS)}, окон {len(WINDOWS)}, средний план ≈ {duration / n_planes:.2f} с")


main()
