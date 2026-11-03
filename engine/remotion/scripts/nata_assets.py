"""Вырезает вставки для ролика «как Ната» (full) из скачанных роликов: вертикальный кроп, без звука.

Запуск: .venv/bin/python -I scripts/nata_assets.py
Источники: public/nata/jean (TikTok @jean_philanthrope), public/nata/raw, raw2 (YouTube), stock-*.mp4 (Pixabay, credits-stock.md).
Время по листам кадров fps=1/шаг смещено на полшага вперёд: брать (номер × шаг − шаг/2).
Кроп: cx = центр по ширине (доля), top/h = доли высоты (обрезать вшитые субтитры снизу). Длина = итоговая длина клипа; скорость <1 = замедление (из исходника берётся длина × скорость).
"""

import subprocess
from pathlib import Path

N = Path("public/nata")
J = {
    "indoor": "jean/7686645658903645473", "street": "jean/7686908382413884704", "park": "jean/7687223092615171360",
    "cafe": "jean/7688017368492133665", "oysters": "jean/7688392643646131489", "paris": "jean/7689129028762078497",
    "steps": "jean/7690240648670088481", "dining": "jean/7691720856334093601", "rooftop": "jean/7692104523740941600",
    "show": "jean/7693951504100658465",
}
# (имя, источник, начало, длина или None для фото, cx, top, h, скорость)
SPECS = [
    ("f-cafe", J["cafe"], 8.0, 3.4, 0.5, 0, 1, 1),
    ("f-closeup", J["show"], 0.0, 1.2, 0.5, 0, 1, 1),
    ("f-steps-face", J["steps"], 19.5, 1.55, 0.5, 0, 1, 0.9),
    ("f-indoor2", J["indoor"], 10.0, 2.8, 0.5, 0, 1, 1),
    ("f-park", J["park"], 6.0, 1.5, 0.5, 0, 1, 1),
    ("f-paris", J["paris"], 2.0, 1.0, 0.5, 0, 1, 1),
    ("f-showcrowd", J["show"], 6.0, 1.0, 0.5, 0, 1, 1),
    ("f-oysters", J["oysters"], 4.0, 1.0, 0.5, 0, 1, 1),
    ("f-showwalk", J["show"], 3.0, 2.7, 0.5, 0, 1, 1),
    ("f-paris2", J["paris"], 8.0, 3.0, 0.5, 0, 1, 1),
    ("f-dining2", J["dining"], 6.0, 2.4, 0.5, 0, 1, 1),
    ("f-park2", J["park"], 18.0, 2.0, 0.5, 0, 1, 1),
    ("p-aitana-car", "raw2/OAAaY7eAxX0", 5.0, None, 0.3, 0, 1, 1),
    ("p-aitana-red", "raw2/OAAaY7eAxX0", 36.0, None, 0.5, 0, 1, 1),
    ("p-aitana-paris", "raw2/OAAaY7eAxX0", 14.0, None, 0.5, 0, 1, 1),
    ("w-aitana", "raw2/OAAaY7eAxX0", 4.8, 1.8, 0.3, 0, 1, 1),
    ("p-copy-phil", "raw2/mv4otuguzeQ", 47.6, None, None, None, None, "216:150:544:870"),
    ("p-copy-stachio", "raw2/mv4otuguzeQ", 63.5, None, None, None, None, "96:170:856:790"),
    ("p-copy-lange", "raw2/mv4otuguzeQ", 71.4, None, None, None, None, "1136:130:540:880"),
    ("p-labubu", "raw2/2NjkIJ-xd8E", 21.0, None, 0.5, 0, 1, 1),
    ("l-rush", "raw2/sJEzWW4stnk", 0.3, 2.3, 0.5, 0, 0.82, 1),
    ("l-queue", "raw2/y3lEneZefkE", 19.0, 2.6, 0.5, 0, 0.8, 1),
    ("l-plush", "raw2/y3lEneZefkE", 37.0, 2.3, 0.5, 0, 0.8, 1),
    ("l-fire", "raw2/sJEzWW4stnk", 153.2, 2.6, 0.5, 0, 0.8, 1),
    ("l-shelves", "raw2/y3lEneZefkE", 3.0, 3.1, 0.4, 0, 0.8, 1),
    ("l-pink", "raw2/sJEzWW4stnk", 111.8, 2.4, 0.5, 0, 0.8, 1),
    ("s-candles", "stock-candles", 2.0, 2.1, 0.55, 0, 1, 1),
    ("s-phone", "stock-phone-trade", 3.0, 2.6, 0.5, 0, 1, 1),
    ("s-chart", "stock-crypto-chart", 4.0, 2.7, 0.6, 0, 1, 1),
    ("s-bars", "stock-bars-fall", 1.0, 3.0, 0.45, 0, 1, 1),
    ("s-money", "stock-money-count", 2.0, 2.7, 0.5, 0, 1, 1),
    ("s-machine", "stock-money-machine", 1.0, 2.5, 0.5, 0, 1, 1),
    ("s-chart2", "stock-crypto-chart", 14.0, 3.5, 0.5, 0, 1, 1),
    # 28.10.2026, правки: окна и вставки не короче 3 с, без застывания (медленнее, если клип короче)
    ("f-steps-slow", J["steps"], 4.0, 4.0, 0.5, 0, 1, 0.85),
    ("f-face2", J["steps"], 0.0, 1.8, 0.5, 0, 1, 1),
    ("f-steps-face2", J["steps"], 19.5, 2.2, 0.5, 0, 1, 0.7),
    ("w-indoor3", J["indoor"], 5.0, 3.1, 0.5, 0, 1, 1),
    ("w-aitana3", "raw2/OAAaY7eAxX0", 4.8, 3.1, 0.3, 0, 1, 1),
    ("w-queue", "raw2/y3lEneZefkE", 19.0, 3.2, 0.5, 0, 0.8, 0.78),
    ("s-money-slow", "stock-money-count", 2.0, 3.0, 0.5, 0, 1, 0.88),
    ("w-plush", "raw2/y3lEneZefkE", 37.0, 3.1, 0.5, 0, 0.8, 0.74),
    ("w-pink", "raw2/sJEzWW4stnk", 111.8, 3.1, 0.5, 0, 0.8, 0.76),
    ("a-grid", "raw2/x2-G4422tYA", 9.0, 2.7, None, None, None, "110:110:1700:956"),
    ("a-count", "raw2/x2-G4422tYA", 15.0, 3.0, None, None, None, "110:110:1700:956"),
    # 28.10 вечер-2: видео-вставки от 4 с (пользователь «секунды 4–5 минимум»)
    ("g-steps6", J["steps"], 4.0, 6.1, 0.5, 0, 1, 1),
    ("g-rooftop6", J["rooftop"], 2.0, 6.1, 0.5, 0, 1, 1),
    ("g-chart45", "raw/FO4f9MATZ94", 54.5, 4.6, None, None, None, "656:0:608:1080"),
    ("g-box7", J["street"], 8.5, 7.0, 0.5, 0, 1, 1),
    ("g-cafe44", J["cafe"], 7.0, 4.5, 0.5, 0, 1, 1),
    ("g-bbc", "raw2/x2-G4422tYA", 9.0, 5.3, None, None, None, "110:110:1700:956"),
    ("g-indoorA", J["indoor"], 0.0, 5.5, 0.5, 0, 1, 1),
    ("g-chart78", "stock-crypto-chart", 4.0, 8.0, 0.6, 0, 1, 1),
    ("g-rush4", "raw2/sJEzWW4stnk", 0.3, 4.1, 0.5, 0, 0.82, 1),
    ("g-money54", "stock-money-count", 2.0, 6.6, 0.5, 0, 1, 1),
    ("g-fire4", "raw2/sJEzWW4stnk", 153.2, 5.0, 0.5, 0, 0.8, 0.52),
    ("g-bars52", "stock-bars-fall", 1.0, 5.4, 0.45, 0, 1, 1),
    ("g-shelves46", "raw2/y3lEneZefkE", 3.0, 4.7, 0.4, 0, 0.8, 1),
    ("g-chart2-43", "stock-crypto-chart", 14.0, 4.4, 0.5, 0, 1, 1),
    ("g-machine43", "stock-money-machine", 1.0, 4.4, 0.5, 0, 1, 1),
    ("g-showwalk52", J["show"], 3.0, 5.4, 0.5, 0, 1, 1),
    ("g-paris53", J["paris"], 8.0, 5.4, 0.5, 0, 1, 1),
]


def probe(src: Path) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(src)], capture_output=True, text=True, check=True).stdout.strip().split(",")
    return int(out[0]), int(out[1])


for name, src, start, length, cx, top, h, speed in SPECS:
    path = N / f"{src}.mp4"
    w0, h0 = probe(path)
    if isinstance(speed, str):  # готовый кроп x:y:w:h (в пикселях 1920x1080), скорость 1
        x, y, w, hh = speed.split(":")
        crop = f"crop={w}:{hh}:{x}:{y}"
        speed = 1
    elif cx is None:
        crop = "null"
    else:
        ch = int(h0 * h)
        cw = min(w0, int(ch * 9 / 16)) // 2 * 2
        x = int(min(max(0, w0 * cx - cw / 2), w0 - cw))
        crop = f"crop={cw}:{ch}:{x}:{int(h0 * top)}"
    if length is None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", str(path), "-frames:v", "1", "-vf", crop,
                        "-q:v", "2", str(N / f"{name}.jpg")], check=True)
        continue
    vf = f"{crop},setpts=PTS/{speed},fps=30"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(length * speed), "-i", str(path), "-an",
                    "-vf", vf, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "15", str(N / f"{name}.mp4")], check=True)
print("готово", len(SPECS))
