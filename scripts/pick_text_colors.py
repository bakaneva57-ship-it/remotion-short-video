"""Подбор цвета огромных слов по реальному фону (контраст + отличие по оттенку).

    .venv/bin/python -I scripts/pick_text_colors.py public/vlad-ultra/vlad.mp4 public/vlad-ultra/vlad-matte.mp4 src/ultra/vlad/contrast.json

Для каждого «удара» берём кадр, где слово появляется, смотрим область под словом (без людей по маске),
считаем среднюю яркость и оттенок фона и выбираем из палитры цвет с лучшим контрастом (WCAG) и самым
далёким оттенком; подряд один и тот же цвет не берём. Список ударов (кадр, верх слова, длина слова,
макс. размер, привязка) держать в синхроне с BEATS в src/ultra/vlad/VladReel.tsx.
"""
import colorsys, json, sys
import cv2
import numpy as np

src, matte, dst = sys.argv[1:4]
# кадр появления слова, y верха, число букв, макс. размер, масштаб кадрировки, привязка к плоскости
BEATS = [(24, 640, 5, 190, 1.0, False), (92, 560, 5, 230, 1.2, True), (136, 600, 5, 240, 1.05, True),
         (198, 540, 8, 230, 1.1, False), (282, 560, 4, 260, 1.0, False), (304, 720, 5, 300, 1.0, False),
         (406, 330, 10, 200, 1.12, False)]
PALETTE = {  # средний цвет заливки
    "fire": (255, 154, 0), "white": (244, 244, 248), "cyan": (88, 192, 255),
    "crimson": (255, 92, 138), "lime": (200, 255, 61), "butter": (255, 228, 92),
}

def lum(rgb):
    c = [(v / 255) / 12.92 if v / 255 <= 0.03928 else (((v / 255) + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

cap, mcap = cv2.VideoCapture(src), cv2.VideoCapture(matte)
def frame(c, i):
    c.set(cv2.CAP_PROP_POS_FRAMES, i)
    ok, f = c.read()
    return f

out, prev = [], None
for n, (at, y, chars, mx, s, plane) in enumerate(BEATS):
    size = min(mx, (1080 * 0.86 / s - (80 if plane else 0)) / (chars * 0.8))
    f = frame(cap, at + 8)
    m = cv2.cvtColor(frame(mcap, at + 8), cv2.COLOR_BGR2GRAY)
    y0, y1 = int(max(0, y)), int(min(1920, y + size * 0.95))
    reg, mk = f[y0:y1, 120:960], m[y0:y1, 120:960] < 60  # без человека
    px = reg[mk] if mk.sum() > 500 else reg.reshape(-1, 3)
    bg = px[:, ::-1].mean(axis=0)  # RGB
    h, sat, _ = colorsys.rgb_to_hsv(*(bg / 255))
    best, scores = None, {}
    for name, col in PALETTE.items():
        L1, L2 = lum(col), lum(bg)
        ratio = (max(L1, L2) + 0.05) / (min(L1, L2) + 0.05)
        ph = colorsys.rgb_to_hsv(*(np.array(col) / 255))[0]
        dh = min(abs(ph - h), 1 - abs(ph - h)) * 2  # 0..1
        hue_f = 1.0 if sat < 0.15 else 0.55 + 0.45 * dh
        sc = ratio * hue_f * (0.85 if name == prev else 1.0)
        scores[name] = round(sc, 2)
        if best is None or sc > scores[best]:
            best = name
    out.append({"beat": n, "tone": best, "bg": [int(v) for v in bg], "score": scores[best]})
    prev = best
    print(n, best, "фон", [int(v) for v in bg], scores)
json.dump(out, open(dst, "w"), ensure_ascii=False, indent=1)
