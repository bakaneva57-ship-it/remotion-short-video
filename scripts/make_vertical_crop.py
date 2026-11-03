"""Вертикальный кроп 1080x1920 (30 к/с, H.264) из горизонтального исходника: кадр едет за лицом.

    .venv/bin/python -I scripts/make_vertical_crop.py <исходник.mp4> <начало_с> <конец_с> <имя>

Пишет public/<имя>.mp4 (дальше по правилам формата B: расшифровка gigaam_transcribe.py, make_cuts.py, detect_faces.py).
Лицо ищет YuNet каждые 0,4 с, положение сглаживается (медиана + среднее). Паузы здесь не режутся: это делает make_cuts.py.
"""
import statistics, subprocess, sys, tempfile, urllib.request
from pathlib import Path
import cv2

src, start, end, name = Path(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
CROP_W = 608
MODEL_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
work = Path(tempfile.mkdtemp(prefix="vcrop-"))
urllib.request.urlretrieve(MODEL_URL, work / "yunet.onnx")
det = cv2.FaceDetectorYN.create(str(work / "yunet.onnx"), "", (1920, 1080), 0.7)

n = max(2, int((end - start) / 0.4) + 1)
ts = [start + (end - start) * k / (n - 1) for k in range(n)]
xs = []
for t in ts:
    png = work / "f.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", str(png)], check=True)
    _, faces = det.detect(cv2.imread(str(png)))
    if faces is not None and len(faces):
        f = max(faces, key=lambda r: r[2] * r[3]); xs.append(f[0] + f[2] / 2)
    else:
        xs.append(xs[-1] if xs else 960)
sm = [statistics.median(xs[max(0, i - 2): i + 3]) for i in range(n)]
cx = [sum(sm[max(0, i - 1): i + 2]) / len(sm[max(0, i - 1): i + 2]) for i in range(n)]
pos = [min(max(c - CROP_W / 2, 0), 1920 - CROP_W) for c in cx]
terms = [f"between(t\\\\,{a - start:.2f}\\\\,{b - start:.2f})*({x0:.1f}+({x1 - x0:.1f})*(t-{a - start:.2f})/{b - a:.2f})"
         for (a, x0), (b, x1) in zip(zip(ts, pos), zip(ts[1:], pos[1:]))]
out = Path("public") / f"{name}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start}", "-t", f"{end - start}", "-i", str(src),
    "-vf", f"crop={CROP_W}:1080:x='{'+'.join(terms)}':y=0,scale=1080:1920:flags=lanczos,fps=30",
    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "30", "-c:a", "aac", "-ar", "48000", str(out)], check=True)
print("готово", out)
