"""План «Скиллы, Blender, Seedance» (IMG_9629, 6.11.2026) в стиле «как Тенфолд», партия tf. Запуск из engine/remotion:
python3 scripts/plans/tf-skills.py  →  src/tenfold/tf-skills.json. Вставки только наши (медиатека, наши ролики, знак Claude).
"""
from tenfold_lib import build

D = "public/tf-skills"
M = "tf-skills"
FIX = {5: "Claude,", 10: "Blender,", 11: "Seedance?"}
DOUBTS = ["Клип 6,73 с, а слово «описании» по расшифровке кончается на 6,92 — длина взята по видео (6,70), финал «описании» может подрезаться."]
ACCENT = {1, 9, 10}  # Критик 6.11: «seedance?» белым — акцентов меньше

WINDOWS: list = []
INSERTS = [
    # «когда ты добавляешь скиллы, Blender, Seedance» — веер из трёх: что именно добавляется (одна вставка ≥ 3 с вместо трёх по 1 с)
    {"kind": "fan", "from": 1.75, "to": 4.95, "media": [
        {"src": "opus-lifehack/claude-star.jpg", "label": "скиллы"},
        {"src": "assets/library/мультики-3д/007-3д-девушки-на-заводе.mp4", "video": True, "from": 1.0, "label": "Blender"},
        {"src": "assets/library/ии-люди-аватары/091-ии-девушка-кот-рыбий-глаз.mp4", "video": True, "from": 0.5, "label": "Seedance"}],
     "height": 480},
    # «как это подключить, рассказала в описании»
    {"kind": "comment", "from": 4.95, "to": 6.70, "text": "читайте описание ↓"},
]
# хук: её лицо + результаты (3D-ролик и нейро-ролик завода), без ника
HOOK = {"text": "", "from": 0.0, "to": 1.75, "cards": ["opus-lifehack/fan-vibe.jpg", "opus-lifehack/fan-whatif.jpg"]}
NICK: list = []
END = {"from": 6.65, "hold": 0.4, "account": ""}  # Критик 6.11: плашка «читайте описание» дописывается — держим 0,4 с
MUSIC = {"src": "assets/music/mixkit-613.mp3", "volume": 0.13}

if __name__ == "__main__":
    build(words_file=f"{D}/IMG_9629-words.json", faces_file=f"{D}/IMG_9629-faces.json", out="src/tenfold/tf-skills.json",
          video=f"{M}/IMG_9629-grade.mp4", duration=6.70, fix=FIX, accent=ACCENT, windows=WINDOWS, inserts=INSERTS, nick=NICK, end=END,
          doubts=DOUBTS, hook=HOOK, music=MUSIC, zone="top", low=True)  # белая футболка: подписи над головой
