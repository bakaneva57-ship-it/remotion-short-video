"""Положение лица по кадрам: нужно, чтобы субтитры не доходили до подбородка (см. docs/projects/reels-church/subtitle-rules.md).

Запуск (из корня проекта, нужен opencv: .venv/bin/pip install opencv-python-headless):
    .venv/bin/python -I scripts/detect_faces.py public/church-cut.mp4 public/church-faces.json

Берёт видео уже БЕЗ пауз (-cut.mp4), режет на кадры 5 в секунду, ищет лица моделью YuNet
(скачивается с github.com/opencv/opencv_zoo, файл face_detection_yunet_2023mar.onnx) и пишет
{"fps": 5, "faces": [{"top": доля высоты, "bottom": доля высоты} | null, ...]}.
Мелкие лица (ниже 6% высоты) считаются фоновыми людьми и отбрасываются; пропуски до 0,6 с закрываются прошлым значением.
"""

import json
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import cv2

MODEL_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
FPS = 5
MIN_FACE_HEIGHT = 0.06
HOLD_FRAMES = 3


def main(video: Path, out: Path) -> None:
    work = Path(tempfile.mkdtemp(prefix="faces-"))
    model = work / "yunet.onnx"
    urllib.request.urlretrieve(MODEL_URL, model)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"fps={FPS},scale=360:-2", "-q:v", "3", str(work / "f_%04d.jpg")],
        check=True,
    )
    detector = cv2.FaceDetectorYN.create(str(model), "", (360, 640), 0.6, 0.3, 5000)
    faces: list[dict | None] = []
    last: dict | None = None
    age = 99
    for frame in sorted(work.glob("f_*.jpg")):
        img = cv2.imread(str(frame))
        h, w = img.shape[:2]
        detector.setInputSize((w, h))
        _, found = detector.detect(img)
        best = None
        if found is not None and len(found) > 0:
            x, y, fw, fh = max(found, key=lambda r: r[2] * r[3])[:4]
            if fh / h >= MIN_FACE_HEIGHT:
                best = {"top": round(float(y / h), 4), "bottom": round(float((y + fh) / h), 4)}
        if best:
            last, age = best, 0
        else:
            age += 1
            if age > HOLD_FRAMES:
                last = None
        faces.append(last)
    out.write_text(json.dumps({"fps": FPS, "faces": faces}))
    print(f"{out}: {len(faces)} отсчётов, без лица {sum(f is None for f in faces)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
