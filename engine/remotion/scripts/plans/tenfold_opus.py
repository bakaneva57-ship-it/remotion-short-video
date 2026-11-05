"""План «Лайфхак Opus 5.5» (IMG_9633, 5.11.2026) в стиле «как Тенфолд Марк», разговорный. Запуск из engine/remotion:
python3 scripts/plans/tenfold_opus.py  →  src/tenfold/opus-lifehack.json. Вставки только наши (медиатека, наши ролики, скрины Студии).
"""
from tenfold_lib import build

D = "public/opus-lifehack"
M = "opus-lifehack"
FIX = {13: "Opus", 14: "5.5,", 37: "переходы,", 46: "своего", 47: "Claude,"}
DOUBTS = ["13,6 с: «музыка, перелёты, проходы» — в подписи «переходы, проходы»; так ли сказано?"]
ACCENT = {2, 3, 13, 14, 21, 22, 35, 50, 92, 103, 106}

INSERTS = [
    {"kind": "number", "from": 0.0, "to": 2.45, "value": 60, "caption": "секунд", "top": 150},
    {"kind": "card", "from": 3.6, "to": 5.3, "media": [{"src": f"{M}/claude-logo.jpg", "fit": "contain"}], "height": 360},
    {"kind": "fan", "from": 5.44, "to": 8.6, "media": [{"src": f"{M}/any-{i}.jpg"} for i in range(5)], "height": 460},
    {"kind": "card", "from": 8.68, "to": 12.2, "media": [{"src": f"{M}/ref-tenfold.mp4", "video": True, "from": 4.0, "label": "@tenfoldmarc"}]},
    {"kind": "screen", "from": 12.2, "to": 15.1, "media": [{"src": f"{M}/layers-crop.png"}], "caption": "Студия завода — разбор по слоям", "height": 300},
    {"kind": "screen", "from": 15.1, "to": 19.2, "media": [{"src": f"{M}/patterns-crop.png"}], "caption": "приёмы автора — в Базе", "height": 420},
    {"kind": "beforeafter", "from": 19.2, "to": 22.3, "media": [
        {"src": f"{M}/ref-tenfold.mp4", "video": True, "from": 10.0, "label": "его"},
        {"src": f"{M}/ours-tenfold.mp4", "video": True, "from": 10.5, "label": "мой"}]},
    {"kind": "fan", "from": 22.38, "to": 25.1, "media": [
        {"src": f"{M}/fan-nata.jpg", "label": "как Ната"}, {"src": f"{M}/fan-kurchanov.jpg", "label": "как Курчанов"},
        {"src": f"{M}/fan-mult.jpg", "label": "мульт"}, {"src": f"{M}/fan-vibe.jpg", "label": "3D"}, {"src": f"{M}/fan-whatif.jpg", "label": "нейро"}]},
    {"kind": "card", "from": 27.3, "to": 30.45, "media": [{"src": "assets/library/экран-нейронки-процесс/064-миниатюры-в-программе.mp4", "video": True}]},
    {"kind": "card", "from": 30.45, "to": 32.8, "media": [{"src": "assets/library/жизнь-работа-за-ноутом/056-ноут-в-кафе-нейронка.mp4", "video": True}]},
    {"kind": "comment", "from": 32.86, "to": 35.3, "text": "читаю описание ↓"},
]
NICK = [{"from": 0, "side": "right"}, {"from": 8.68, "side": "left"}, {"from": 19.2, "side": "right"}, {"from": 27.3, "side": "left"}]
END = {"from": 38.5, "hold": 2.5, "account": "@DADARIA_AI"}

if __name__ == "__main__":
    build(words_file=f"{D}/IMG_9633-words.json", faces_file=f"{D}/IMG_9633-faces.json", out="src/tenfold/opus-lifehack.json",
          video=f"{M}/IMG_9633-final.mp4", duration=38.75, fix=FIX, accent=ACCENT, windows=[], inserts=INSERTS, nick=NICK, end=END,
          doubts=DOUBTS)
