"""Плашка «Инстаграм автора» для конца ролика «Курчанов»: скриншот профиля (его собственный аккаунт), обрезан до шапки
(без строки состояния телефона и без сетки постов), лежит на бумаге в клетку, всплывает и чуть парит. 720x640, 2.2 с.
Запуск: .venv/bin/python scripts/kurchanov_insta_card.py"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "public/kurchanov/insta_profile.jpg"
OUT = ROOT / "public/kurchanov/clips/cards3"; OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS, S = 720, 640, 30, 2
PAPER, GRID = (207, 203, 193), (189, 185, 175)
im = Image.open(SRC).convert("RGB")
sx = im.width / 920                                              # координаты просмотра 920 px
crop = im.crop((0, int(150 * sx), im.width, int(790 * sx)))      # от ника до кнопок: аватар, цифры, био, ссылка
cw = 600; ch = int(crop.height * cw / crop.width)
card = crop.resize((cw * S, ch * S), Image.LANCZOS)
mask = Image.new("L", card.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=30 * S, fill=255)
card = card.convert("RGBA"); card.putalpha(mask)
ease = lambda t: 1 - (1 - min(max(t, 0), 1)) ** 3
def back(t, s=1.7):
    t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1
def frame(t):
    bg = Image.new("RGB", (W * S, H * S), PAPER); d = ImageDraw.Draw(bg); off = (t * 6) % 16
    for x in range(-16, W + 16, 16): d.line(((x + off) * S, 0, (x + off) * S, H * S), fill=GRID, width=S)
    for y in range(-16, H + 16, 16): d.line((0, (y + off * .6) * S, W * S, (y + off * .6) * S), fill=GRID, width=S)
    bg = bg.convert("RGBA")
    u = back(t / 0.5); sc = 0.55 + 0.45 * min(u, 1.08); ang = (1 - ease(t / 0.5)) * -6 + 0.8 * math.sin(t * 2)
    c = card.resize((int(card.width * sc), int(card.height * sc)), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC)
    x = int(W * S / 2 - c.width / 2); y = int(H * S / 2 - c.height / 2 + 6 * math.sin(t * 3) * S)
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 95), mask=c.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(16 * S))
    bg.paste(sh, (x + 4 * S, y + 14 * S), sh); bg.paste(c, (x, y), c)
    return bg.convert("RGB").resize((W, H), Image.LANCZOS)
d = OUT / "insta_f"; d.mkdir(exist_ok=True)
for f in range(int(2.2 * FPS)): frame(f / FPS).save(d / f"{f:04d}.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(d / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", str(OUT / "cta_insta.mp4")], check=True)
for p in d.glob("*.png"): p.unlink()
d.rmdir(); print("готово")
