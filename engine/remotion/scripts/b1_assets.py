"""Вставки для ролика партии 28.10 №1 (мультик брату через Claude Code). Запуск: .venv/bin/python -I scripts/b1_assets.py
Источники: мультик «Макс» (~/Movies/Ролики/kids-max, свои субтитры внизу срезаны), «Три кота» (референс пользователя, 852x480),
фоны и герои public/lyova (Magnific). Длина = итоговая длина клипа.
"""

import subprocess
from pathlib import Path

from paths import DESKTOP_MEDIA, RENDERS

OUT = Path("public/b1")
MULT = RENDERS / "kids-max"
FULL = MULT / "лёва-мультик-полный-v2.mp4"
CATS = OUT / "raw/cats.mp4"
CROP_MULT = "crop=1651:929:134:0"  # 16:9 без вшитых субтитров
CROP_CATS = "crop=852:440:0:20"

SPECS = [  # имя, источник, начало, длина (None = кадр), фильтр
    ("c-intro", FULL, 4.0, 3.3, CROP_MULT),
    ("c-race", FULL, 470.2, 3.3, CROP_MULT),
    ("c-moral", FULL, 241.0, 2.2, CROP_MULT),
    ("c-final", FULL, 584.0, 2.2, CROP_MULT),
    ("c-pilot", MULT / "лёва-пилот.mp4", 3.0, 1.9, CROP_MULT),
    ("c-garage1", MULT / "лёва-гараж-v1.mp4", 20.0, 1.9, CROP_MULT),
    ("c-track", FULL, 10.0, None, CROP_MULT),
    ("cats-home", CATS, 31.0, 3.4, CROP_CATS),
    ("cats-sailor", CATS, 125.5, 3.4, CROP_CATS),
    ("cats-logo", CATS, 306.8, None, "null"),
    # 28.10 вечер: видео-вставки от 4 с, результат (мультик) в хуке и чаще
    ("c-hook", FULL, 4.0, 6.2, CROP_MULT),
    ("c-room", FULL, 130.0, 5.6, CROP_MULT),
    ("c-garage2", MULT / "лёва-гараж-v2.mp4", 30.0, 4.3, CROP_MULT),
    ("c-race4", FULL, 470.2, 4.4, CROP_MULT),
    ("c-moral4", FULL, 241.0, 5.0, CROP_MULT),
    ("cats-home4", CATS, 31.0, 4.8, CROP_CATS),
    ("cats-sailor45", CATS, 125.5, 4.6, CROP_CATS),
]

for name, src, start, length, vf in SPECS:
    if length is None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", str(src), "-frames:v", "1", "-vf", vf, "-q:v", "2",
                        str(OUT / f"{name}.jpg")], check=True)
        continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(length), "-i", str(src), "-an", "-vf", f"{vf},fps=30",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "15", str(OUT / f"{name}.mp4")], check=True)
print("готово", len(SPECS))
