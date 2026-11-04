"""Карточка «повторяемый формат»: три телефона с разными роликами Khaby Lame на бумаге в клетку (720x640, 2.1 с).
Запуск: .venv/bin/python scripts/kurchanov_khaby_triple.py"""
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))  # соседний paths.py и при запуске с -I
from paths import WORK  # noqa: E402
KW = WORK / "kurchanov"; KW.mkdir(parents=True, exist_ok=True)
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
K = ROOT / "public/kurchanov/clips"; OUT = K / "cards3"; OUT.mkdir(exist_ok=True, parents=True)
W, H, S = 720, 640, 2
PAPER, GRID, INK = (207, 203, 193), (189, 185, 175), (28, 28, 30)
cw, ch = 214, 380                      # экран телефона 9:16
xs = [38, 253, 468]; y0 = 130
bg = Image.new("RGB", (W * S, H * S), PAPER); d = ImageDraw.Draw(bg)
for x in range(0, W, 16): d.line((x * S, 0, x * S, H * S), fill=GRID, width=S)
for y in range(0, H, 16): d.line((0, y * S, W * S, y * S), fill=GRID, width=S)
for x in xs:
    sh = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(((x - 8 + 5) * S, (y0 - 8 + 14) * S, (x + cw + 8 + 5) * S, (y0 + ch + 8 + 14) * S), radius=34 * S, fill=(0, 0, 0, 70))
    bg.paste(sh, (0, 0), sh)
    d.rounded_rectangle(((x - 8) * S, (y0 - 8) * S, (x + cw + 8) * S, (y0 + ch + 8) * S), radius=32 * S, fill=INK)
bg = bg.resize((W, H), Image.LANCZOS); bg.save(str(KW / "triple_bg.png"))
mask = Image.new("L", (cw * S, ch * S), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw * S - 1, ch * S - 1), radius=26 * S, fill=255)
mask = mask.resize((cw, ch), Image.LANCZOS); mask.save(str(KW / "triple_mask.png"))
clips = [("kh/JG8sEqHWkVg.mp4", 6.6), ("kh/uMLPNVYBkdQ.mp4", 10.5), ("kh/3CTf_PkIKs4.mp4", 12.5)]
cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(KW / "triple_bg.png"), "-loop", "1", "-i", str(KW / "triple_mask.png")]
for f, ss in clips: cmd += ["-ss", str(ss), "-t", "2.4", "-i", str(K / f)]
fg = ";".join(f"[{i+2}:v]scale={cw}:{ch},format=yuva420p[c{i}];[c{i}][1:v]alphamerge[m{i}]" for i in range(3))
fg += ";[0:v][m0]overlay=%d:%d[o0];[o0][m1]overlay=%d:%d[o1];[o1][m2]overlay=%d:%d,format=yuv420p[o]" % (xs[0], y0, xs[1], y0, xs[2], y0)
cmd += ["-filter_complex", fg, "-map", "[o]", "-t", "2.2", "-r", "30", "-c:v", "libx264", "-crf", "14", str(OUT / "khaby_triple.mp4")]
r = subprocess.run(cmd, capture_output=True, text=True); print(r.stderr[-600:] or "готово")
