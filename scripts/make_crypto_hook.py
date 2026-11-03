"""Нарезка исходника заказчика в вертикальный ролик 9:16 (без выреза фона, пляж остаётся).

    .venv/bin/python -I scripts/make_crypto_hook.py <исходник.mp4> <папка_вывода>

Куски (секунды исходника) заданы в SEGMENTS: границы по словам расшифровки, паузы длиннее ~0,4 с и паразиты вырезаны.
Кроп 608x1080 -> 720x1280 по лицу (детектор YuNet, медиана по куску). Пишет hook-cut.mp4 (со звуком, 30 fps).
"""
import subprocess, sys, tempfile, urllib.request, statistics
from pathlib import Path
import cv2

SEGMENTS = [(92.18, 97.55), (4.37, 14.55), (15.98, 16.80), (17.35, 25.05), (26.05, 37.40), (38.40, 43.45)]
CROP_W = 608
MODEL_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
work = Path(tempfile.mkdtemp(prefix="crypto-"))
model = work / "yunet.onnx"
urllib.request.urlretrieve(MODEL_URL, model)
det = cv2.FaceDetectorYN.create(str(model), "", (1920, 1080), 0.7)

def face_track(s, e):
    """x центра лица каждые 0,4 с, сглажено: кроп плавно едет за лицом."""
    n = max(2, int((e - s) / 0.4) + 1)
    ts = [s + (e - s) * k / (n - 1) for k in range(n)]
    xs = []
    for t in ts:
        png = work / "f.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", str(png)], check=True)
        _, faces = det.detect(cv2.imread(str(png)))
        if faces is not None and len(faces):
            f = max(faces, key=lambda r: r[2] * r[3])
            xs.append(f[0] + f[2] / 2)
        else:
            xs.append(xs[-1] if xs else 960)
    sm = []
    for i in range(n):
        win = xs[max(0, i - 2): i + 3]
        sm.append(statistics.median(win))
    out_ = []
    for i in range(n):
        win = sm[max(0, i - 1): i + 2]
        cx = sum(win) / len(win)
        out_.append(min(max(cx - CROP_W / 2, 0), 1920 - CROP_W))
    return [(t - s, x) for t, x in zip(ts, out_)]

def x_expr(track):
    terms = []
    for (t0, x0), (t1, x1) in zip(track, track[1:]):
        terms.append(f"between(t\\,{t0:.2f}\\,{t1:.2f})*({x0:.1f}+({x1 - x0:.1f})*(t-{t0:.2f})/{t1 - t0:.2f})")
    return "+".join(terms)

parts = []
for i, (s, e) in enumerate(SEGMENTS):
    track = face_track(s, e)
    print(f"seg {i}: {s}-{e} crop_x {track[0][1]:.0f}..{track[-1][1]:.0f}")
    p = work / f"s{i}.mp4"
    d = e - s
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s}", "-t", f"{d}", "-i", str(src),
        "-vf", f"crop={CROP_W}:1080:x='{x_expr(track)}':y=0,scale=720:1280:flags=lanczos,fps=30",
        "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "30",
        "-c:a", "aac", "-ar", "48000", "-af", f"afade=t=in:d=0.03,afade=t=out:st={d-0.06:.2f}:d=0.06", str(p)], check=True)
    parts.append(p)
lst = work / "l.txt"
lst.write_text("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out / "hook-cut.mp4")], check=True)
print("done", out)
