"""Операторская работа референса: для каждого плана считает общий наезд/отъезд и панораму камеры.

Запуск:  .venv/bin/python -I scripts/camera_motion.py <видео.mp4> <cuts.txt> <выход.json>
cuts.txt: времена склеек в секундах, по одному в строке (ffmpeg select='gt(scene,0.25)').
Метод: по кадрам плана (6 к/с, масштаб 320 px) находим опорные точки фона, считаем аффинное преобразование с поворотом
и масштабом без перекоса (RANSAC), копим масштаб и сдвиг. Движение героев по большому фону отсекается как выбросы.
Классы: static / zoom_in / zoom_out / pan_left / pan_right / pan_up / pan_down.
"""
import json
import math
import sys

import cv2
import numpy as np

video, cuts_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
cuts = [float(x) for x in open(cuts_path)]
cap = cv2.VideoCapture(video)
fps = cap.get(cv2.CAP_PROP_FPS) or 25
total = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
bounds = [0.0] + cuts + [total]
STEP = 1 / 6
result = []
for i in range(len(bounds) - 1):
    a, b = bounds[i] + 0.15, bounds[i + 1] - 0.1
    if b - a < 0.6:
        result.append({"shot": i, "start": round(bounds[i], 2), "dur": round(bounds[i + 1] - bounds[i], 2), "class": "short"})
        continue
    # Сравниваются только первый и последний кадр плана, поэтому читаем только их (раньше — все 6 к/с: 10 мин видео ≈ 6 мин счёта).
    stamps = []
    t = a
    while t < b:
        stamps.append(t)
        t += STEP
    def grab(t):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, f = cap.read()
        return cv2.cvtColor(cv2.resize(f, (320, 180)), cv2.COLOR_BGR2GRAY) if ok else None

    frames = [g for g in [grab(stamps[0])] if g is not None] if stamps else []
    for t in reversed(stamps[1:]):  # последний кадр, который читается (как раньше: чтение шло до первого сбоя)
        if frames and (g := grab(t)) is not None:
            frames.append(g)
            break
    # Сравниваем начало и конец плана напрямую (ORB + RANSAC): накопление по кадрам на длинных планах копит ошибку.
    orb = cv2.ORB_create(800)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

    def estimate(f0, f1):
        k0, d0 = orb.detectAndCompute(f0, None)
        k1, d1 = orb.detectAndCompute(f1, None)
        if d0 is None or d1 is None or len(k0) < 15 or len(k1) < 15:
            return None
        m = sorted(bf.match(d0, d1), key=lambda x: x.distance)[:150]
        if len(m) < 12:
            return None
        src = np.float32([k0[x.queryIdx].pt for x in m]).reshape(-1, 1, 2)
        dst = np.float32([k1[x.trainIdx].pt for x in m]).reshape(-1, 1, 2)
        mat, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2.0)
        if mat is None or inl.sum() < 10:
            return None
        return math.hypot(mat[0, 0], mat[1, 0]), mat[0, 2] / 320, mat[1, 2] / 180, int(inl.sum())

    est = estimate(frames[0], frames[-1]) if len(frames) >= 2 else None
    dur = len(stamps) * STEP
    if est is None:
        result.append({"shot": i, "start": round(bounds[i], 2), "dur": round(bounds[i + 1] - bounds[i], 2), "class": "unknown"})
        continue
    zoom_total, tx, ty, inliers = est
    log_scale = math.log(zoom_total)
    cls = "static"
    if abs(log_scale) > 0.05:
        cls = "zoom_in" if log_scale > 0 else "zoom_out"
    elif abs(tx) > 0.05 and abs(tx) >= abs(ty):
        cls = "pan_left" if tx > 0 else "pan_right"
    elif abs(ty) > 0.05:
        cls = "pan_up" if ty > 0 else "pan_down"
    used = inliers
    result.append({
        "shot": i, "start": round(bounds[i], 2), "dur": round(bounds[i + 1] - bounds[i], 2),
        "class": cls, "zoom_total": round(zoom_total, 3), "pan_x": round(tx, 3), "pan_y": round(ty, 3),
        "zoom_per_sec": round((zoom_total - 1) / max(dur, 0.1), 3), "samples": used,
    })
json.dump(result, open(out_path, "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(r["class"] for r in result))
