"""Вырезает персонажей с фона (локально, rembg) и обрезает по контуру: JPG из папки персонажа -> PNG с прозрачностью.

Запуск:  .venv/bin/python -I scripts/cutout.py <папка с jpg> <папка вывода>
Модель u2net скачивается при первом запуске (~170 МБ). Для глянцевых машинок подходит; тень на полу остаётся мягкой, обрезается по маске.
"""
import sys
from pathlib import Path

from PIL import Image
from rembg import new_session, remove

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
session = new_session("isnet-general-use")
for jpg in sorted(src.glob("*.jpg")):
    out = remove(Image.open(jpg).convert("RGB"), session=session, alpha_matting=False)
    box = out.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
    if box:
        out = out.crop(box)
    out.save(dst / f"{jpg.stem}.png")
    print(jpg.name, out.size)
