"""Две анимированные карточки-вставки (720x790) для «Курчанов»: без текста и без чужого видео.
 view1: «рилс смотрят один раз»: глаз и счётчик «1»; scales: «несправедливо»: весы с перекосом.
Запуск: .venv/bin/python scripts/kurchanov_cards.py"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "public/kurchanov/clips/cards"; OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS, SS = 720, 790, 30, 2
BG, FG, ACC = (16, 16, 24), (245, 245, 245), (255, 212, 0)
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
ease_out = lambda t: 1 - (1 - min(max(t, 0), 1)) ** 3
def back(t, s=1.9):
    t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1

def write(name, nframes, draw):
    d = OUT / f"{name}_frames"; d.mkdir(exist_ok=True)
    for f in range(nframes):
        im = Image.new("RGB", (W * SS, H * SS), BG); draw(ImageDraw.Draw(im), f / FPS)
        im.resize((W, H), Image.LANCZOS).save(d / f"{f:04d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(d / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", str(OUT / f"{name}.mp4")], check=True)
    for p in d.glob("*.png"): p.unlink()
    d.rmdir()

def view1(d, t):
    s = SS; cx, cy = W * s // 2, 280 * s
    k = ease_out(t / 0.45)                       # глаз раскрывается
    rw, rh = 190 * s, 105 * s * k
    d.ellipse((cx - rw, cy - rh, cx + rw, cy + rh), outline=FG, width=9 * s)
    if k > 0.3:
        pr = 52 * s * min(1, (k - 0.3) / 0.7)
        d.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), fill=FG)
        d.ellipse((cx - 18 * s, cy - 18 * s, cx + 18 * s, cy + 18 * s), fill=BG)
    n = back((t - 0.7) / 0.5)                    # цифра «1» выпрыгивает
    if t > 0.7:
        f = ImageFont.truetype(FONT, int(330 * s * max(n, 0.01)), index=1)
        d.text((cx, 590 * s), "1", font=f, fill=ACC, anchor="mm")

def scales(d, t):
    s = SS; px, py = W * s // 2, 250 * s            # ось
    tilt = back((t - 0.5) / 0.9) * 13 if t > 0.5 else 0   # градусы: тяжёлая сторона слева опускается
    a = math.radians(tilt); L = 250 * s
    lx, ly = px - L * math.cos(a), py + L * math.sin(a)
    rx, ry = px + L * math.cos(a), py - L * math.sin(a)
    d.line((px, py + 330 * s, px, py), fill=FG, width=12 * s)                    # стойка
    d.rectangle((px - 130 * s, py + 320 * s, px + 130 * s, py + 345 * s), fill=FG)
    d.line((lx, ly, rx, ry), fill=FG, width=14 * s)                              # коромысло
    d.ellipse((px - 20 * s, py - 20 * s, px + 20 * s, py + 20 * s), fill=ACC)
    for (x, y, big) in ((lx, ly, True), (rx, ry, False)):
        d.line((x, y, x - 90 * s, y + 200 * s), fill=FG, width=5 * s); d.line((x, y, x + 90 * s, y + 200 * s), fill=FG, width=5 * s)
        d.pieslice((x - 100 * s, y + 140 * s, x + 100 * s, y + 260 * s), 0, 180, fill=FG)
        r = (70 if big else 22) * s * min(1, max(t / 0.4, 0.001)) if t < 99 else 0
        d.ellipse((x - r, y + 140 * s - 2 * r, x + r, y + 140 * s), fill=ACC if big else FG)

write("view1", int(3.6 * FPS), view1)
write("scales", int(5.6 * FPS), scales)
print("готово:", OUT)
