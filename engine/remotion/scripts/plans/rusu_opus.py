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
CARDS = [(1.6, 2.6, "ЗА 60 СЕКУНД"), (7.5, 8.6, "ЛЮБОЙ РОЛИК"), (17.0, 18.1, "СВОЯ СИСТЕМА"),
         (26.4, 27.4, "ДЛЯ ВАС"), (33.3, 34.5, "ЧИТАЙТЕ ОПИСАНИЕ")]
# вставки из жизни / экранов на весь экран (смысл слова)
FULLS = [
    {"from": 6.3, "to": 7.5, "src": f"{L}/экран-чаты-соцсети/099-рилс-собака-и-картина.mp4", "at": 2.0, "why": "копировать любой ролик: чужие рилсы"},
    {"from": 9.4, "to": 10.9, "src": f"{M}/ref-tenfold.mp4", "at": 5.5, "why": "«вот этот ролик» — сам ролик"},
    {"from": 14.4, "to": 15.6, "src": f"{L}/экран-монтаж-звук/040-капкат-таймлайн-крупно.mp4", "at": 2.0, "why": "монтаж"},
    {"from": 32.2, "to": 33.3, "src": f"{L}/экран-нейронки-процесс/105-ноут-генерация-портрета-крупно.mp4", "at": 1.0, "why": "получить результат"},
    {"from": 36.4, "to": 37.6, "src": f"{L}/жизнь-работа-за-ноутом/061-бали-бассейн-ноут.mp4", "at": 3.0, "why": "просто, легко"},
]
# окна-скриншоты со скруглёнными углами (низ кадра, не на лицо)
WINDOWS = [
    {"from": 11.4, "to": 12.9, "src": f"{M}/patterns-crop.png", "w": 700, "h": 387, "why": "шрифты, слои"},
    {"from": 18.2, "to": 19.6, "src": f"{M}/studio-layers.png", "w": 700, "h": 440, "why": "своя система"},
    {"from": 23.7, "to": 24.9, "src": f"{M}/live-kurchanov.mp4", "video": True, "at": 12.0, "w": 440, "h": 440, "why": "другие ролики"},
    {"from": 24.9, "to": 26.1, "src": f"{M}/live-mult.mp4", "video": True, "at": 20.0, "w": 440, "h": 440, "why": "другие ролики"},
    {"from": 30.8, "to": 32.1, "src": f"{M}/upload-crop.png", "w": 600, "h": 410, "why": "загрузить в нейронку"},
]
ZOOMS = [1.0, 1.4, 1.15, 1.55, 1.25, 1.0, 1.35, 1.12, 1.5, 1.2]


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
        if any(c0 <= (a + b) / 2 < c1 for c0, c1, _ in CARDS):  # на карточке — её слово, подписи нет
            continue
        caps.append({"from": round(a, 3), "to": round(max(b, a + 0.45), 3),
                     "words": [{"text": clean(w["text"]).upper(), "accent": (w["i"] in ACCENT) or (n % 2 == 0 and w is g[-1] and len(g) > 1)} for w in g]})
    # смена плана: каждые ≥ 0.85 с на начале фразы; окна — только умеренный зум (лицо выше окна)
    duration = round(min(38.7, ws[-1]["end"] + 0.15), 2)
    starts = sorted({c["from"] for c in caps})
    cuts, last = [0.0], 0.0
    for s in starts:
        if s - last >= 0.85:
            cuts.append(s); last = s
    shots = []
    for k, a in enumerate(cuts):
        b = cuts[k + 1] if k + 1 < len(cuts) else duration
        z = ZOOMS[k % len(ZOOMS)]
        if any(w["from"] < b and w["to"] > a for w in WINDOWS):
            z = min(z, 1.15)
        shots.append({"from": a, "to": round(b, 3), "zoom": z})
    plan = {"video": f"{M}/IMG_9633-grade.mp4", "duration": duration, "anchor": [0.49, 0.39], "shots": shots, "captions": caps,
            "cards": [{"from": a, "to": b, "text": t} for a, b, t in CARDS], "fulls": FULLS, "windows": WINDOWS,
            "music": {"src": "assets/music/mixkit-613.mp3", "volume": 0.13}, "end": {"from": round(duration - 0.3, 2)}}
    out = Path("src/rusu/rusu-opus.json")
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    n_planes = len(shots) + len(CARDS) + len(FULLS)  # смены плана: кадры человека + карточки + вставки
    print(f"{out}: подписей {len(caps)} ({len(caps) / duration * 10:.1f} на 10 с), слов в подписи {sum(len(c['words']) for c in caps) / len(caps):.1f}, "
          f"кадров человека {len(shots)}, карточек {len(CARDS)}, вставок {len(FULLS)}, окон {len(WINDOWS)}, средний план ≈ {duration / n_planes:.2f} с")


main()
