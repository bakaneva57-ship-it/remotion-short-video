"""Фон за персонажем из фото: вырезает человека (rembg, локально) и закрашивает место (OpenCV).
Результат: assets/backdrops/man.jpg и woman.jpg (на них смотрит create_dialogue.py).
Запуск (из engine/remotion): .venv/bin/python ../blender/dialog/make_backdrops.py <фото_он.HEIC|jpg> <фото_она.HEIC|jpg>
Модель rembg (~170 МБ) скачивается при первом запуске. Закрашенное пятно прячется за 3D-персонажем."""
import os, subprocess, sys, tempfile
import cv2, numpy as np
from PIL import Image, ImageOps
from rembg import new_session, remove

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "backdrops")
os.makedirs(OUT, exist_ok=True)
sess = new_session("u2net_human_seg")
tmp = tempfile.mkdtemp()
for who, src in zip(("man", "woman"), sys.argv[1:3]):
    jpg = os.path.join(tmp, who + ".jpg")
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "92", "-Z", "1500", src, "--out", jpg], check=True, capture_output=True)
    im = ImageOps.exif_transpose(Image.open(jpg)).convert("RGB")
    mask = (np.array(remove(im, session=sess, only_mask=True)) > 100).astype(np.uint8) * 255
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    small = cv2.resize(bgr, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    ms = cv2.resize(mask, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
    out = cv2.resize(cv2.inpaint(small, ms, 9, cv2.INPAINT_TELEA), (bgr.shape[1], bgr.shape[0]), interpolation=cv2.INTER_CUBIC)
    blur = cv2.GaussianBlur(out, (0, 0), 28)       # заплатка должна выглядеть размытой, а не чёткой
    m3 = cv2.GaussianBlur(mask, (0, 0), 14).astype(np.float32)[..., None] / 255.0
    out = (out * (1 - m3) + blur * m3).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, who + ".jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(who, "человек занимал %.0f%% кадра" % (100 * (mask > 0).mean()))
