"""Карточки-вставки 720x640 для «Курчанов» (сплит 50/50). Всё постоянно движется, без текста чужих брендов.
 view1 (рилс смотрят один раз), scales (несправедливо), followers (популярным, богатым), repeat (повторяемый формат),
 gift (бесплатно), lesson (урок), calendar (две недели), profile (ссылка в шапке профиля).
Запуск: .venv/bin/python scripts/kurchanov_cards2.py"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "public/kurchanov/clips/cards2"; OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS, S = 720, 640, 30, 2
BG, FG, ACC, DIM = (16, 16, 24), (245, 245, 245), (255, 212, 0), (70, 70, 88)
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
clamp = lambda t: min(max(t, 0.0), 1.0)
ease = lambda t: 1 - (1 - clamp(t)) ** 3
def back(t, s=1.9):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def font(sz): return ImageFont.truetype(FONT, int(sz * S), index=1)

def render(name, dur, draw):
    d = OUT / f"{name}_f"; d.mkdir(exist_ok=True)
    for f in range(int(dur * FPS)):
        im = Image.new("RGB", (W * S, H * S), BG); draw(ImageDraw.Draw(im), f / FPS)
        im.resize((W, H), Image.LANCZOS).save(d / f"{f:04d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(d / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", str(OUT / f"{name}.mp4")], check=True)
    for p in d.glob("*.png"): p.unlink()
    d.rmdir()

def E(d, x, y, rx, ry, **kw): d.ellipse(((x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S), **kw)
def R(d, x0, y0, x1, y1, r=0, **kw): d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=r * S, **kw)
def T(d, x, y, s, sz, fill=FG, anchor="mm"): d.text((x * S, y * S), s, font=font(sz), fill=fill, anchor=anchor)
def L(d, pts, w, fill=FG): d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(w * S))
def P(d, pts, **kw): d.polygon([(x * S, y * S) for x, y in pts], **kw)

def view1(d, t):
    cx, cy = 360, 215
    k = ease(t / 0.4)
    for i in range(3):                                   # расходящиеся кольца
        u = ((t * 0.9 + i / 3) % 1)
        E(d, cx, cy, 150 + 110 * u, (92 + 70 * u) * k, outline=(255, 255, 255, 0) if False else tuple(int(a + (b - a) * (1 - u) * 0.5) for a, b in zip(BG, FG)), width=3 * S)
    E(d, cx, cy, 150, 92 * k, outline=FG, width=8 * S, fill=BG)
    if k > 0.3:
        look = math.sin(t * 2.2) * 26                    # зрачок «смотрит»
        E(d, cx + look, cy, 46, 46, fill=FG); E(d, cx + look, cy, 16, 16, fill=BG)
    if t > 0.6:
        n = back((t - 0.6) / 0.45); bob = math.sin(t * 5) * 5
        T(d, cx, 470 + bob, "1", 260 * max(n, 0.02), ACC)

def scales(d, t):
    px, py = 360, 190
    u = t - 0.4
    tilt = (14 * (1 - math.exp(-3.2 * u) * math.cos(8 * u)) if u > 0 else 0) + 1.8 * math.sin(t * 2.4)   # постоянно качаются
    a = math.radians(tilt); Ln = 240
    lx, ly = px - Ln * math.cos(a), py + Ln * math.sin(a)
    rx, ry = px + Ln * math.cos(a), py - Ln * math.sin(a)
    L(d, [(px, py), (px, py + 330)], 12); R(d, px - 120, py + 320, px + 120, py + 342, 8, fill=FG)
    L(d, [(lx, ly), (rx, ry)], 13); E(d, px, py, 18, 18, fill=ACC)
    for x, y, big in ((lx, ly, True), (rx, ry, False)):
        sw = math.sin(t * 3.1 + (0 if big else 1.7)) * 7
        L(d, [(x, y), (x - 85 + sw, y + 175)], 4); L(d, [(x, y), (x + 85 + sw, y + 175)], 4)
        d.pieslice(((x - 95 + sw) * S, (y + 125) * S, (x + 95 + sw) * S, (y + 225) * S), 0, 180, fill=FG)
        r = (62 if big else 20) * ease(t / 0.4)
        E(d, x + sw, y + 125 - r, r, r, fill=ACC if big else FG)

def followers(d, t):
    k = ease(t / 2.4); val = int(160_000_000 * k * k) + int(t * 90_000)
    s = f"{val:,}".replace(",", " ")
    pulse = 1 + 0.04 * math.sin(t * 7)
    cx, cy = 360, 190
    pts = []
    for i in range(10):                                  # звезда
        r = (100 if i % 2 == 0 else 42) * pulse; ang = -math.pi / 2 + i * math.pi / 5 + t * 0.6
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    P(d, pts, fill=ACC)
    T(d, 360, 420, s, 92 if len(s) < 11 else 80, FG)
    for i in range(14):                                  # искры вверх
        u = (t * 0.7 + i * 0.173) % 1; x = 60 + (i * 53) % 600
        E(d, x, 620 - 560 * u, 5 * (1 - u) + 1, 5 * (1 - u) + 1, fill=ACC)

def repeat(d, t):
    for i in range(3):
        x = 120 + i * 240; u = back((t - i * 0.18) / 0.4)
        sc = max(u, 0.01); on = (t * 3) % 3
        glow = 1 if int(on) == i else 0
        R(d, x - 85 * sc, 320 - 190 * sc, x + 85 * sc, 320 + 190 * sc, 18, outline=ACC if glow else FG, width=(8 if glow else 5) * S, fill=(30, 30, 44) if glow else BG)
        P(d, [(x - 22 * sc, 290), (x - 22 * sc, 350), (x + 30 * sc, 320)] if sc > 0.2 else [(0, 0), (0, 0), (0, 0)], fill=ACC if glow else FG)
        R(d, x - 60 * sc, 250 + 125 * sc, x + 60 * sc, 262 + 125 * sc, 6, fill=DIM)

def gift(d, t):
    cx = 360; bob = abs(math.sin(t * 4.2)) * 38
    R(d, cx - 140, 330, cx + 140, 540, 12, fill=ACC)                                  # коробка
    R(d, cx - 160, 270 - bob, cx + 160, 340 - bob, 12, fill=(255, 235, 120))          # крышка
    R(d, cx - 24, 270 - bob, cx + 24, 540, 0, fill=(230, 60, 60))                      # лента
    E(d, cx - 40, 240 - bob, 40, 28, outline=(230, 60, 60), width=14 * S); E(d, cx + 40, 240 - bob, 40, 28, outline=(230, 60, 60), width=14 * S)
    for i in range(16):                                                               # конфетти
        u = (t * 0.8 + i * 0.131) % 1; ang = i * 0.7854 * 0.8
        x = cx + math.cos(ang) * 330 * u; y = 260 + math.sin(ang) * 280 * u - 110 * u + 260 * u * u
        E(d, x, y, 9, 9, fill=(ACC, FG, (230, 60, 60), (90, 200, 255))[i % 4])

def lesson(d, t, dur=3.2):
    R(d, 90, 130, 630, 470, 22, fill=(30, 30, 44), outline=FG, width=5 * S)
    p = 1 + 0.07 * math.sin(t * 6)
    E(d, 360, 300, 62 * p, 62 * p, fill=ACC)
    P(d, [(342, 268), (342, 332), (392, 300)], fill=BG)
    R(d, 90, 500, 630, 520, 10, fill=DIM); R(d, 90, 500, 90 + 540 * clamp(t / dur), 520, 10, fill=ACC)
    E(d, 90 + 540 * clamp(t / dur), 510, 17, 17, fill=FG)
    for i in range(3):                                                                 # бегущие «строки урока»
        R(d, 130 + ((t * 80 + i * 70) % 150), 160 + i * 14, 330 + ((t * 80 + i * 70) % 150), 168 + i * 14, 4, fill=DIM)

def calendar(d, t, dur=2.0):
    n = int(clamp(t / dur) * 14 + 0.3)
    for i in range(14):
        r, c = divmod(i, 7); x = 62 + c * 90; y = 210 + r * 150
        done = i < n
        R(d, x, y, x + 78, y + 126, 14, fill=ACC if done else (30, 30, 44), outline=FG, width=3 * S)
        if done:
            sc = back((t * FPS_ - i * 0) * 0 + 1)
            L(d, [(x + 18, y + 64), (x + 34, y + 82), (x + 62, y + 40)], 9, BG)
    E(d, 360, 90, 52 + 4 * math.sin(t * 8), 52 + 4 * math.sin(t * 8), outline=ACC, width=7 * S)
    L(d, [(360, 90), (360, 58)], 7, ACC); L(d, [(360, 90), (386, 104)], 7, ACC)

def profile(d, t):
    bob = abs(math.sin(t * 5)) * 26
    E(d, 360, 130, 70, 70, fill=FG); R(d, 280, 195, 440, 260, 30, fill=FG)              # аватар
    R(d, 190, 285, 530, 305, 10, fill=DIM); R(d, 230, 320, 490, 336, 8, fill=DIM)
    R(d, 150, 365, 570, 435, 35, fill=ACC)                                              # ссылка
    L(d, [(210, 400), (250, 400)], 8, BG); L(d, [(270, 400), (360, 400)], 8, BG); E(d, 205, 400, 14, 14, outline=BG, width=5 * S)
    cx, cy = 360, 560 - bob
    P(d, [(cx, cy - 78), (cx - 62, cy), (cx - 24, cy), (cx - 24, cy + 70), (cx + 24, cy + 70), (cx + 24, cy), (cx + 62, cy)], fill=FG)

FPS_ = FPS
render("view1", 2.8, view1)
render("scales", 5.9, scales)
render("followers", 3.5, followers)
render("repeat", 2.2, repeat)
render("gift", 2.9, gift)
render("lesson", 3.2, lesson)
render("calendar", 2.0, calendar)
render("profile", 2.7, profile)
print("готово:", OUT)
