"""Цвет и мягкая кожа для говорящей головы (бесплатно, без внешних сервисов).

Запуск (из корня проекта):
    .venv/bin/python -I scripts/nata_beauty.py public/nata/proba-cut.mp4 public/nata/proba-graded.mp4

Шум: лёгкий hqdn3d, едва заметная резкость. Цвет не меняем (контраст/тепло/насыщенность = 1: пользователь 28.10.2026 «пережарил»).
Кожа только на лице: лицо ищет YuNet (models/yunet.onnx) каждый кадр, внутри мягкого овала двойной
bilateral-фильтр (сглаживает пятна, края глаз/губ/волос остаются), 15% исходной текстуры сохраняется.
Звук копируется без изменений.
"""

from __future__ import annotations

import subprocess
import sys

import cv2
import numpy as np

CONTRAST = 1.0  # цветокор убран: «очень пережарил картинку» (пользователь 28.10.2026)
WARM_R = 1.0
COOL_B = 1.0
SATURATION = 1.0
SHARPEN = 0.12  # едва заметная резкость
SKIN = 0.7  # сила сглаживания на лице (0 = выключено)
KEEP_TEXTURE = 0.15
DENOISE = "hqdn3d=1.2:1.2:4:4"  # лёгкое шумоподавление до резкости: картинка чище, без «пластика»


def channel_lut(gain: float) -> np.ndarray:
    x = np.arange(256, dtype=np.float32) / 255
    y = np.clip(((x - 0.5) * CONTRAST + 0.5) * gain, 0, 1)
    return (y * 255).astype(np.uint8)


LUTS = [channel_lut(COOL_B), channel_lut(1.0), channel_lut(WARM_R)]  # BGR


def grade(frame: np.ndarray) -> np.ndarray:
    out = cv2.merge([cv2.LUT(c, lut) for c, lut in zip(cv2.split(frame), LUTS)])
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = np.clip(hsv[..., 1].astype(np.float32) * SATURATION, 0, 255).astype(np.uint8)
    out = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    blur = cv2.GaussianBlur(out, (0, 0), 1.2)
    return cv2.addWeighted(out, 1 + SHARPEN, blur, -SHARPEN, 0)


def smooth_faces(frame: np.ndarray, faces) -> np.ndarray:
    if faces is None or SKIN <= 0:
        return frame
    h, w = frame.shape[:2]
    out = frame.copy()
    for face in faces:
        x, y, fw, fh = (float(v) for v in face[:4])
        cx, cy = x + fw / 2, y + fh * 0.55
        ax, ay = fw * 0.62, fh * 0.78
        x0, x1 = int(max(0, cx - ax * 1.3)), int(min(w, cx + ax * 1.3))
        y0, y1 = int(max(0, cy - ay * 1.3)), int(min(h, cy + ay * 1.3))
        if x1 - x0 < 20 or y1 - y0 < 20:
            continue
        crop = frame[y0:y1, x0:x1]
        smooth = cv2.bilateralFilter(cv2.bilateralFilter(crop, 15, 30, 9), 9, 30, 7)  # фиксированный диаметр: в разы быстрее
        smooth = cv2.addWeighted(smooth, 1 - KEEP_TEXTURE, crop, KEEP_TEXTURE, 0)
        mask = np.zeros(crop.shape[:2], np.float32)
        cv2.ellipse(mask, (int(cx - x0), int(cy - y0)), (int(ax), int(ay)), 0, 0, 360, 1, -1)
        mask = cv2.GaussianBlur(mask, (0, 0), max(5, fw / 10))[..., None] * SKIN
        out[y0:y1, x0:x1] = (crop * (1 - mask) + smooth * mask).astype(np.uint8)
    return out


def main(src: str, dst: str) -> None:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src],
        capture_output=True, text=True, check=True,
    ).stdout.strip().split(",")
    w, h = int(probe[0]), int(probe[1])
    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", DENOISE, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    writer = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-",
         "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
         "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p", "-c:a", "copy", dst],
        stdin=subprocess.PIPE,
    )
    # Лица ищем на уменьшенном кадре (быстрее), координаты масштабируем обратно
    scale = 0.4
    det = cv2.FaceDetectorYN.create("models/yunet.onnx", "", (int(w * scale), int(h * scale)), 0.7)
    size = w * h * 3
    count = 0
    while True:
        raw = reader.stdout.read(size)
        if len(raw) < size:
            break
        frame = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
        _, faces = det.detect(cv2.resize(frame, (int(w * scale), int(h * scale))))
        if faces is not None:
            faces = faces.copy()
            faces[:, :4] /= scale
        writer.stdin.write(grade(smooth_faces(frame, faces)).tobytes())
        count += 1
    writer.stdin.close()
    writer.wait()
    reader.wait()
    print(f"{dst}: {count} кадров")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
