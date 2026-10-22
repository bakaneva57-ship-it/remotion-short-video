import cv2, json, sys, glob
files = sorted(glob.glob(sys.argv[1] + "/*.jpg"))
det = cv2.FaceDetectorYN.create(sys.argv[2], "", (360, 640), 0.6, 0.3, 5000)
out = []
for i, f in enumerate(files):
    img = cv2.imread(f); h, w = img.shape[:2]
    det.setInputSize((w, h))
    _, faces = det.detect(img)
    if faces is None or len(faces) == 0:
        out.append({"i": i}); continue
    x, y, fw, fh = max(faces, key=lambda r: r[2] * r[3])[:4]
    out.append({"i": i, "top": float(y / h), "bottom": float((y + fh) / h), "left": float(x / w), "right": float((x + fw) / w)})
json.dump(out, open(sys.argv[3], "w"))
print(len(out), sum("top" in o for o in out))
