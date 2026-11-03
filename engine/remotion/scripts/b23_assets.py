"""Вставки для роликов партии 28.10 №2 (автомонтаж вместо монтажёров) и №3 (понимает ли ИИ юмор).
Источники: свои готовые ролики (~/Movies/Ролики), оригиналы референсов (Ната, Курчанов), исходник Милены (public/church.mp4),
съёмка пользователя (inbox/nata). Вертикальные, без обрезки. Запуск: .venv/bin/python -I scripts/b23_assets.py
"""

import subprocess
from pathlib import Path

from paths import DESKTOP_MEDIA, RENDERS

M = RENDERS
NATA_ORIG = DESKTOP_MEDIA / "ЛУЧШИЙ МОНТАЖ/ната монтаж/2fd1c457d3144d63ae31a99e2baff6be.MP4"
SPECS = [  # папка, имя, источник, начало, длина
    ("b2", "r-vlad", M / "ВЛАД/vlad-v3.mp4", 10.0, 6.6),
    ("b2", "r-nata-orig", NATA_ORIG, 0.0, 8.6),
    ("b2", "r-nata-ours", M / "ЧЕРНОВИКИ/nata-proba-v2-черновик.mp4", 0.0, 6.4),
    ("b2", "r-kurch-orig", M / "КАК КУРЧАНОВ/2026-10-27 16.54.40.mp4", 0.0, 7.2),
    ("b2", "r-kurch-ours", M / "КАК КУРЧАНОВ/КУРЧАНОВ-ФИНАЛ-v8.mp4", 0.0, 6.4),
    ("b2", "r-mult", M / "мульт-гайд-память-v5.mp4", 5.0, 5.6),
    ("b2", "r-b1", M / "ЧЕРНОВИКИ/партия28-1-черновик.mp4", 0.0, 5.6),
    ("b2", "r-church-b2", M / "reels-church/milena-church-memes-v4.mp4", 52.0, 8.6),
    # 29.10: «за вот такой ролик (700 000)» = ролик монтажёров из «февраля»; «0 ₽» = сырой исходник Кореи и наш монтаж в этом стиле
    ("b2", "r-feb", M / "КАК ФЕВРАЛЬ/IMG_4552.MOV", 8.0, 5.4),
    ("b2", "r-korea-raw", Path("public/p2all-cut.mp4"), 0.0, 5.4),
    ("b2", "r-p80", M / "проба-80-v5.mp4", 0.0, 5.0),
    ("b3", "r-church", M / "reels-church/milena-church-memes-v4.mp4", 0.0, 7.2),
    ("b3", "r-church-src", Path("public/church.mp4"), 3.0, 4.6),
    ("b3", "r-bible", M / "reels-church/milena-church-memes-v4.mp4", 39.8, 4.8),
    ("b3", "r-church2", M / "reels-church/milena-church-memes-v4.mp4", 44.0, 5.4),
    ("b3", "r-church3", M / "reels-church/milena-church-memes-v4.mp4", 60.0, 5.4),
    ("b3", "r-kurch-orig", M / "КАК КУРЧАНОВ/2026-10-27 16.54.40.mp4", 20.0, 6.6),
    ("b3", "r-kurch-ours", M / "КАК КУРЧАНОВ/КУРЧАНОВ-ФИНАЛ-v8.mp4", 20.0, 6.0),
    ("b3", "r-decor", Path("inbox/nata/IMG_8834.MOV"), 1.0, 5.8),
    # «классный монтаж сразу на многих роликах»: наш свежий ролик в стиле Наты и мультик-гайд
    ("b3", "r-jean", M / "КАК НАТА/жан-филантроп-v3.mp4", 0.0, 4.8),
    ("b3", "r-mult3", M / "мульт-гайд-память-v5.mp4", 20.0, 4.8),
]

for folder, name, src, start, length in SPECS:
    if length == 0 or not Path(src).exists():
        continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(length), "-i", str(src), "-an",
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "15", f"public/{folder}/{name}.mp4"], check=True)
print("готово")
