"""Трекинг плоскости (стена, земля) в видео: для каждого кадра матрица H, которая переводит
координаты опорного кадра в координаты текущего. Нужна, чтобы текст «стоял» в сцене.

    .venv/bin/python -I scripts/track_plane.py public/ultra-source.mp4 public/ultra-plane.json \
        --start 100 --count 120 --roi 0.45,0.03,0.93,0.47 [--matte public/ultra-matte.mp4]

--roi x0,y0,x1,y1 (доли кадра опорного кадра) — прямоугольник на плоскости, за которой следим.
--matte: видео-маска людей; точки на людях игнорируются (они двигаются сами).
Результат: JSON {w, h, fps, start, H: [[9 чисел] на кадр]} в пикселях исходного видео.
"""
import argparse, json
import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--start", type=int, default=0)
ap.add_argument("--count", type=int, default=0)
ap.add_argument("--roi", default="0.1,0.5,0.9,0.95")
ap.add_argument("--matte")
ap.add_argument("--cuts", default="", help="кадры реальных склеек через запятую (отсчёт от начала видео): на них трекинг начинается заново")
ap.add_argument("--similarity", action="store_true", help="только сдвиг/поворот/масштаб (камера почти стоит): меньше дрейфа")
a = ap.parse_args()

cap = cv2.VideoCapture(a.src)
W, H = int(cap.get(3)), int(cap.get(4)); fps = cap.get(5)
mcap = cv2.VideoCapture(a.matte) if a.matte else None
S = 480 / W  # работаем в уменьшенном размере
sw, sh = int(W * S), int(H * S)
x0, y0, x1, y1 = [float(v) for v in a.roi.split(",")]

def read(c, idx):
    c.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, fr = c.read()
    return fr if ok else None

def prep(idx):
    fr = read(cap, idx)
    if fr is None:
        return None, None
    g = cv2.cvtColor(cv2.resize(fr, (sw, sh)), cv2.COLOR_BGR2GRAY)
    m = np.full((sh, sw), 255, np.uint8)
    if mcap is not None:
        mf = read(mcap, idx)
        if mf is not None:
            m = cv2.resize(cv2.cvtColor(mf, cv2.COLOR_BGR2GRAY), (sw, sh))
            m = cv2.erode(cv2.threshold(m, 40, 255, cv2.THRESH_BINARY_INV)[1], np.ones((9, 9)))
    return g, m

roi = np.zeros((sh, sw), np.uint8)
roi[int(y0 * sh):int(y1 * sh), int(x0 * sw):int(x1 * sw)] = 255

cut_set = {int(c) for c in a.cuts.split(",") if c.strip()}
prev, pm = prep(a.start)
total = a.count or int(cap.get(7)) - a.start
Hs = [np.eye(3)]
cum = np.eye(3)  # опорный кадр -> текущий (в уменьшенных координатах)
# точки ищем в области плоскости, перенесённой в текущий кадр
for i in range(1, total):
    cur, cm = prep(a.start + i)
    if cur is None:
        break
    if a.start + i in cut_set:  # новая сцена: опорный кадр = этот
        cum = np.eye(3)
        prev, pm = cur, cm
        Hs.append(cum.copy())
        continue
    warped_roi = cv2.warpPerspective(roi, cum, (sw, sh))
    mask = cv2.bitwise_and(warped_roi, pm)
    pts = cv2.goodFeaturesToTrack(prev, 300, 0.01, 7, mask=mask)
    if pts is not None and len(pts) >= 8:
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, pts, None, winSize=(21, 21), maxLevel=3)
        ok = st.ravel() == 1
        if ok.sum() >= 8:
            if a.similarity:
                A, inl = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                Hm = None if A is None else np.vstack([A, [0, 0, 1]])
            else:
                Hm, inl = cv2.findHomography(pts[ok], nxt[ok], cv2.RANSAC, 2.0)
            if Hm is not None:
                cum = Hm @ cum
    Hs.append(cum.copy())
    prev, pm = cur, cm

# из уменьшенных координат в пиксели исходника: Hfull = D^-1 * Hs * D, D = scale(S)
D = np.diag([S, S, 1.0])
out = []
for h in Hs:
    hf = np.linalg.inv(D) @ h @ D
    hf /= hf[2, 2]
    out.append([float(v) for v in hf.ravel()])
json.dump({"w": W, "h": H, "fps": fps, "start": a.start, "H": out}, open(a.dst, "w"))
print("кадров:", len(out), "последняя H:", np.round(np.array(out[-1]).reshape(3, 3), 3).tolist())
