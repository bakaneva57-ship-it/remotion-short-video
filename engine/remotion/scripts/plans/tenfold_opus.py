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
INSERTS = [
    {"kind": "number", "from": 0.0, "to": 2.45, "value": 60, "caption": "секунд", "top": 150},
    {"kind": "fan", "from": 3.6, "to": 8.0, "media": [{"src": f"{M}/any-0.jpg"}, {"src": f"{M}/any-1.jpg"}, {"src": f"{M}/claude-star.jpg"},
                                                       {"src": f"{M}/any-2.jpg"}, {"src": f"{M}/any-3.jpg"}], "height": 480},
    {"kind": "card", "from": 8.0, "to": 11.3, "media": [{"src": f"{M}/ref-tenfold.mp4", "video": True, "from": 4.0, "label": "@tenfoldmarc — оригинал"}]},
    {"kind": "beforeafter", "from": 19.2, "to": 22.38, "media": [
        {"src": f"{M}/ref-tenfold.mp4", "video": True, "from": 10.0, "label": "его"},
        {"src": f"{M}/ours-tenfold.mp4", "video": True, "from": 10.5, "label": "мой"}]},
    {"kind": "fan", "from": 22.38, "to": 26.9, "media": [
        {"src": f"{M}/fan-nata.jpg", "label": "как Ната"}, {"src": f"{M}/fan-kurchanov.jpg", "label": "как Курчанов"},
        {"src": f"{M}/fan-mult.jpg", "label": "мульт"}, {"src": f"{M}/fan-vibe.jpg", "label": "3D"}, {"src": f"{M}/fan-whatif.jpg", "label": "нейро"}]},
    {"kind": "fan", "from": 27.9, "to": 30.4, "media": [{"src": f"{M}/many-{i}.jpg"} for i in range(5)]},
    {"kind": "screen", "from": 30.4, "to": 32.9, "media": [{"src": f"{M}/upload-crop.png"}], "caption": "Студия завода — загрузить ролик", "height": 380},
    {"kind": "comment", "from": 32.9, "to": 37.4, "text": "читаю описание ↓"},
]
HOOK = {"text": "", "from": 0.0, "to": 2.45, "cards": [f"{M}/hook-his.jpg", f"{M}/hook-ours.jpg"]}
# 6.11: ник убрать со всех роликов (и плашку, и финал); лёгкая музыка; цветокор (-grade.mp4: контраст, резкость, вибранс)
NICK: list = []
END = {"from": 38.5, "hold": 0.6, "account": ""}
MUSIC = {"src": "assets/music/mixkit-613.mp3", "volume": 0.07}

if __name__ == "__main__":
    build(words_file=f"{D}/IMG_9633-words.json", faces_file=f"{D}/IMG_9633-faces.json", out="src/tenfold/opus-lifehack.json",
          video=f"{M}/IMG_9633-grade.mp4", duration=38.75, fix=FIX, accent=ACCENT, windows=WINDOWS, inserts=INSERTS, nick=NICK, end=END,
          doubts=DOUBTS, hook=HOOK, music=MUSIC)
