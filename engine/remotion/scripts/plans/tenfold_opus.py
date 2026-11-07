"""План «Лайфхак Opus 5.5» (IMG_9633, 5.11.2026) в стиле «как Тенфолд Марк», разговорный. Запуск из engine/remotion:
python3 scripts/plans/tenfold_opus.py  →  src/tenfold/opus-lifehack.json. Вставки только наши (медиатека, наши ролики, скрины Студии).
"""
from tenfold_lib import build

D = "public/opus-lifehack"
M = "opus-lifehack"
FIX = {13: "Opus", 14: "5.5,", 37: "переходы,", 38: "", 46: "своего", 47: "Claude,"}
DOUBTS = ["13,6 с: «музыка, перелёты, проходы» — в подписи «переходы» (слово «проходы» убрано); так ли сказано?"]
ACCENT = {2, 3, 13, 14, 21, 22, 35, 50, 92, 103, 106}

# Критик, круг 1 (5.11): меньше вставок и длиннее (5–8 с, как у автора), встык, широкие окна, по словам
WINDOWS = [{"kind": "checklist", "from": 11.3, "to": 19.2, "title": "Разбор ролика по слоям",
            "items": [["шрифты", 11.68], ["слои", 12.72], ["музыка", 13.12], ["переходы", 13.6], ["монтаж", 14.52], ["своя система Claude", 17.28]]}]
# Критик, круг 2 (6.11, 64/100): вставки по словам и ≥ 4 с встык; веер живой (в центре играет оригинал); последний веер и
# короткий скрин слиты в одно окно Студии; хук-цифра ниже верхней зоны Reels
INSERTS = [
    # цифры «60 секунд» нет: подписи сверху (zone top) встали бы на неё, а она повторяет подпись «за 60 секунд» (6.11)
    # «недавно появилась Opus 5.5, и теперь мы можем копировать абсолютно» — окно Claude
    {"kind": "card", "from": 2.45, "to": 7.36, "media": [{"src": f"{M}/claude-star.jpg", "label": "Claude"}], "text": "Opus 5.5", "height": 420},
    # «любой ролик… я взяла вот этот ролик» — веер роликов, в центре играет оригинал автора
    # 6.11, круг 4: «когда говорится "вот этот ролик" надо его и показывать всегда» — веер на «любой ролик», дальше сам ролик крупно
    {"kind": "fan", "from": 7.36, "to": 9.42, "media": [{"src": f"{M}/any-0.jpg"}, {"src": f"{M}/any-1.jpg"},
        {"src": f"{M}/ref-tenfold.mp4", "video": True, "from": 4.0, "label": "этот ролик"}, {"src": f"{M}/any-2.jpg"}, {"src": f"{M}/any-3.jpg"}],
     "height": 480},
    {"kind": "card", "from": 9.42, "to": 11.3, "media": [{"src": f"{M}/ref-tenfold.mp4", "video": True, "from": 5.5, "label": "вот этот ролик"}],
     "height": 640},
    {"kind": "beforeafter", "from": 19.2, "to": 23.2, "media": [
        {"src": f"{M}/ref-tenfold.mp4", "video": True, "from": 10.0, "label": "его"},
        {"src": f"{M}/ours-tenfold-clean.mp4", "video": True, "from": 10.5, "label": "мой"}]},
    # «с разными другими роликами… могу сделать для вас»
    # Критик, круг 3: веер живой — играют наши готовые ролики (копии из «Ролики»), без кадра с чужим вшитым текстом
    {"kind": "fan", "from": 23.2, "to": 27.9, "media": [
        {"src": f"{M}/live-nata.mp4", "video": True, "from": 5.0, "label": "как Ната"},
        {"src": f"{M}/live-kurchanov.mp4", "video": True, "from": 12.0, "label": "как Курчанов"},
        {"src": f"{M}/live-mult.mp4", "video": True, "from": 30.0, "label": "мульт"},
        {"src": f"{M}/live-vibe-clean.mp4", "video": True, "from": 6.0, "label": "3D"},  # 6.11: без верхней полосы — там вшит ник @dadaria_ai
        {"src": f"{M}/live-whatif.mp4", "video": True, "from": 10.0, "label": "нейро"}]},
    # «огромное количество контента… загрузить в нейронку и получить результат» — Студия завода
    {"kind": "screen", "from": 27.9, "to": 32.9, "media": [{"src": f"{M}/upload-crop.png"}], "caption": "Студия завода — загрузить ролик", "height": 330},  # без полстроки «Загрузки» снизу
    {"kind": "comment", "from": 32.9, "to": 37.4, "text": "читайте описание ↓"},  # как она говорит (Критик, круг 3)
]
HOOK = {"text": "", "from": 0.0, "to": 2.45, "cards": [f"{M}/hook-his.jpg", f"{M}/hook-ours.jpg"]}
# 6.11: ник убрать со всех роликов (и плашку, и финал); лёгкая музыка; цветокор (-grade.mp4: контраст, резкость, вибранс)
NICK: list = []
END = {"from": 38.5, "hold": 0.0, "account": ""}
MUSIC = {"src": "assets/music/mixkit-613.mp3", "volume": 0.13}  # 0,07 — на 20–25 дБ тише речи (Критик 6.11)

if __name__ == "__main__":
    build(words_file=f"{D}/IMG_9633-words.json", faces_file=f"{D}/IMG_9633-faces.json", out="src/tenfold/opus-lifehack.json",
          video=f"{M}/IMG_9633-grade.mp4", duration=38.75, fix=FIX, accent=ACCENT, windows=WINDOWS, inserts=INSERTS, nick=NICK, end=END,
          doubts=DOUBTS, hook=HOOK, music=MUSIC, zone="top", low=True)  # белая футболка и чашка: подписи всегда над головой
