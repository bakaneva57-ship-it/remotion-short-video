"""План «Блог на 15 000, который заблокировали» (IMG_9641, 5.11.2026) в стиле «как Тенфолд Марк», разговорный. Запуск из engine/remotion:
python3 scripts/plans/tenfold_blog.py  →  src/tenfold/blog-15k.json. Вставки — наша медиатека и её фото (library/persona), без стоков.
"""
from tenfold_lib import build

D = "public/blog-15k"
M = "blog-15k"
L = "assets/library"
# паразиты вне подписей («короче», «типа», «ну, там», «вот», «и-и-и», повтор «но»), ошибки распознавания
FIX = {34: "", 75: "", 85: "", 86: "", 177: "", 186: "", 187: "", 128: "", 72: "это,", 90: "5", 102: "trial", 103: "Reels,",
       107: "чё, почему?", 124: "демотивирует", 147: "тоже", 204: "даже"}
DOUBTS = ["в подписях убраны «короче», «типа», «ну, там», «вот», «и-и-и» и повтор «но» — звук остаётся; так ок?"]
ACCENT = {8, 9, 18, 19, 33, 41, 46, 67, 124, 170, 199, 81, 82, 83, 96, 97, 130, 131, 155, 209, 210, 219, 239}

# Критик к «Лайфхаку» (5.11): вставки длиннее (≥ 4 с), встык, широкие окна, фото с наездом
INSERTS = [
    {"kind": "number", "from": 0.0, "to": 3.1, "value": 15000, "caption": "человек в блоге", "top": 120},
    {"kind": "fan", "from": 3.4, "to": 10.6, "media": [{"src": f"{L}/фото-деньги-оплаты/042.jpg", "label": "400 000 ₽ / мес"},
        {"src": f"{L}/жизнь-работа-за-ноутом/122-кафе-совместная-работа.mp4", "video": True, "label": "команда"},
        {"src": f"{L}/фото-деньги-оплаты/174.jpg"}], "height": 500},
    {"kind": "banned", "from": 12.6, "to": 17.6, "text": "Аккаунт заблокирован", "caption": "и полгода тишины"},
    {"kind": "fan", "from": 17.6, "to": 24.0, "media": [{"src": f"{L}/фото-просмотры-результаты/{n}.jpg"} for n in ("702", "211", "455")], "height": 480},
    {"kind": "chart", "from": 24.0, "to": 30.1, "points": [["100K", 100000], ["10K", 10000], ["5K", 5000], ["100", 100]], "caption": "просмотры: тогда → сейчас"},
    {"kind": "card", "from": 32.6, "to": 36.6, "media": [{"src": f"{M}/me-2.jpg", "label": "та же я"}]},
    {"kind": "fan", "from": 41.0, "to": 46.0, "media": [{"src": f"{L}/фото-соцсети-ленты/{n}.jpg"} for n in ("671", "688", "703", "737")], "height": 480},
    {"kind": "card", "from": 51.0, "to": 55.0, "media": [{"src": f"{M}/me-3d.png", "label": "новый образ"}]},
    {"kind": "chart", "from": 55.0, "to": 58.2, "points": [["сейчас", 10], ["", 300], ["", 3000], ["цель", 30000]], "caption": "строить заново — и больше"},
    {"kind": "card", "from": 63.4, "to": 70.3, "media": [{"src": f"{L}/жизнь-работа-за-ноутом/131-девушка-с-ноутом-на-кровати.mp4", "video": True, "label": "с нуля"}]},
    {"kind": "comment", "from": 73.6, "to": 77.4, "text": "держись, мы с тобой ❤"},
    {"kind": "fan", "from": 79.1, "to": 84.0, "media": [{"src": f"{L}/фото-соцсети-ленты/{n}.jpg"} for n in ("672", "687", "692", "707")], "height": 480},
]
HOOK = {"text": "", "from": 0.0, "to": 3.1, "cards": [f"{M}/hook-profile.png", f"{M}/me-2.jpg"]}
NICK = [{"from": 0, "side": "right"}, {"from": 12.6, "side": "left"}, {"from": 24.1, "side": "right"}, {"from": 41.5, "side": "left"},
        {"from": 55.1, "side": "right"}, {"from": 74.1, "side": "left"}]
END = {"from": 84.2, "hold": 2.5, "account": "@DADARIA_AI"}

if __name__ == "__main__":
    build(words_file=f"{D}/IMG_9641-words.json", faces_file=f"{D}/IMG_9641-faces.json", out="src/tenfold/blog-15k.json",
          video=f"{M}/IMG_9641-final.mp4", duration=84.15, fix=FIX, accent=ACCENT, windows=[], inserts=INSERTS, nick=NICK, end=END,
          doubts=DOUBTS, hook=HOOK)
