"""Маска человека для видео (Robust Video Matting, ONNX, только CPU).

    .venv/bin/python scripts/make_matte.py public/ultra-source.mp4 public/ultra-matte.mp4 [--start N --count N]

Результат: чёрно-белое видео (белое = человек), тех же размеров и fps, H.264.
Модель: models/rvm_mobilenetv3_fp32.onnx (PeterL1n/RobustVideoMatting, GPL-3.0).
"""
import argparse, json, subprocess, time
import numpy as np
import onnxruntime as ort

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--start", type=int, default=0, help="с какого кадра (для проб)")
ap.add_argument("--count", type=int, default=0, help="сколько кадров, 0 = все")
ap.add_argument("--ratio", type=float, default=0.4, help="downsample_ratio модели")
a = ap.parse_args()

info = json.loads(subprocess.check_output(
    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
     "stream=width,height,r_frame_rate", "-of", "json", a.src]))["streams"][0]
W, H = info["width"], info["height"]
num, den = map(int, info["r_frame_rate"].split("/"))
fps = num / den

vf = f"select='gte(n,{a.start})'" if a.start else "null"
dec = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-i", a.src, "-vf", vf, "-fps_mode", "passthrough",
     "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
     "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
     "-g", "30", a.dst],
    stdin=subprocess.PIPE)

sess = ort.InferenceSession("models/rvm_mobilenetv3_fp32.onnx", providers=["CPUExecutionProvider"])
rec = [np.zeros((1, 1, 1, 1), np.float32) for _ in range(4)]
ratio = np.array([a.ratio], np.float32)

n, t0, size = 0, time.time(), W * H * 3
while not a.count or n < a.count:
    buf = dec.stdout.read(size)
    if len(buf) < size:
        break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    src = img.transpose(2, 0, 1)[None]
    _, pha, *rec = sess.run(None, dict(src=src, r1i=rec[0], r2i=rec[1], r3i=rec[2], r4i=rec[3],
                                       downsample_ratio=ratio))
    enc.stdin.write((np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8).tobytes())
    n += 1
    if n % 30 == 0:
        print(f"{n} кадров, {(time.time() - t0) / n:.2f} с/кадр", flush=True)

enc.stdin.close()
dec.stdout.close()
dec.kill()
enc.wait()
print(f"готово: {n} кадров за {time.time() - t0:.0f} с, код выхода кодера {enc.returncode}")
