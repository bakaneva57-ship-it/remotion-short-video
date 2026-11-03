"""CTA-карточки «Курчанов» (720x640) в системе «Лучшего монтажа» / Наты (docs/projects/nata/README.md):
 светлая бумага в клетку #CFCBC1, оранжевая плашка #F4561F, белая ссылка-карточка с иконкой ссылки, веер карточек внахлёст
 с поворотами ±5-8° и тенью, цифра-герой, точки прогресса (как «Day 3/30»). Всё постоянно движется.
 cta_free (бесплатно: купон «0 ₽»), cta_fan (урок: веер карточек), cta_link (две недели: точки + ссылка в шапке).
Запуск: .venv/bin/python scripts/kurchanov_cards3.py"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "public/kurchanov/clips/cards3"; OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS, S = 720, 640, 30, 2
PAPER, GRID, ORANGE, WHITE, INK = (207, 203, 193), (189, 185, 175), (244, 86, 31), (250, 250, 247), (28, 28, 30)
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
clamp = lambda t: min(max(t, 0.0), 1.0)
ease = lambda t: 1 - (1 - clamp(t)) ** 3
def back(t, s=1.7):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def font(sz): return ImageFont.truetype(FONT, int(sz * S), index=1)

def paper(t):
    im = Image.new("RGB", (W * S, H * S), PAPER); d = ImageDraw.Draw(im)
    off = (t * 6) % 16                                          # клетка медленно «едет»
    for x in range(-16, W + 16, 16): d.line(((x + off) * S, 0, (x + off) * S, H * S), fill=GRID, width=S)
    for y in range(-16, H + 16, 16): d.line((0, (y + off * 0.6) * S, W * S, (y + off * 0.6) * S), fill=GRID, width=S)
    return im

def layer_card(size, draw_fn, angle, pos, shadow=True, base=None):
    """нарисовать карточку на прозрачном слое, повернуть, положить с тенью"""
    w, h = size
    card = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(card), w, h)
    card = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    x, y = int(pos[0] * S - card.width / 2), int(pos[1] * S - card.height / 2)
    if shadow:
        sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 90), mask=card.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(14 * S)); base.alpha_composite(sh, (x + 6 * S, y + 14 * S)) if False else None
        base.paste(sh, (x + 4 * S, y + 12 * S), sh)
    base.paste(card, (x, y), card)

def render(name, dur, frame):
    d = OUT / f"{name}_f"; d.mkdir(exist_ok=True)
    for f in range(int(dur * FPS)):
        im = frame(f / FPS).convert("RGB")
        im.resize((W, H), Image.LANCZOS).save(d / f"{f:04d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(d / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", str(OUT / f"{name}.mp4")], check=True)
    for p in d.glob("*.png"): p.unlink()
    d.rmdir()

# 1. «бесплатно»: купон с цифрой-героем «0 ₽», наклон, блёстки
def free(t):
    base = paper(t).convert("RGBA")
    u = back((t - 0.05) / 0.5); ang = -7 + 3 * math.sin(t * 2.2)
    def coupon(d, w, h):
        d.rounded_rectangle((0, 0, w * S, h * S), radius=22 * S, fill=WHITE)
        d.rectangle((0, 0, w * S, 78 * S), fill=ORANGE); d.rounded_rectangle((0, 0, w * S, 78 * S), radius=22 * S, fill=ORANGE)
        d.rectangle((0, 40 * S, w * S, 78 * S), fill=ORANGE)
        for i in range(8): d.ellipse(((20 + i * 62) * S, 48 * S, (36 + i * 62) * S, 64 * S), fill=WHITE)   # перфорация
        d.text((w * S / 2, 218 * S), "0 ₽", font=font(150), fill=INK, anchor="mm")
        d.line((40 * S, 330 * S, (w - 40) * S, 330 * S), fill=(200, 200, 195), width=3 * S)
        d.rounded_rectangle((40 * S, 352 * S, (w - 40) * S, 392 * S), radius=10 * S, fill=INK)
    sc = max(u, 0.05)
    layer_card((520, 420), coupon, ang, (360, 320 + 10 * math.sin(t * 3)), True, base)
    d = ImageDraw.Draw(base)
    for i in range(12):                                               # блёстки вокруг
        a = t * 1.3 + i * 0.52; r = 250 + 30 * math.sin(t * 3 + i)
        x, y = 360 + r * math.cos(a) * 1.15, 320 + r * math.sin(a) * 0.82
        s = (7 + 5 * math.sin(t * 6 + i)) * S
        d.polygon([(x * S, y * S - s * 1.6), (x * S + s * .5, y * S), (x * S, y * S + s * 1.6), (x * S - s * .5, y * S)], fill=ORANGE)
    return base

# 2. «урок»: веер из трёх вертикальных карточек-видео внахлёст, ложатся по очереди
def fan(t):
    base = paper(t).convert("RGBA")
    spec = [(-8, 200, 0.0), (0, 360, 0.25), (7, 520, 0.5)]
    for i, (ang, cx, t0) in enumerate(spec):
        u = back((t - t0) / 0.5); dy = (1 - u) * -420
        sway = 2.2 * math.sin(t * 2.4 + i)
        def card(d, w, h, i=i):
            d.rounded_rectangle((0, 0, w * S, h * S), radius=18 * S, fill=WHITE)
            d.rounded_rectangle((12 * S, 12 * S, (w - 12) * S, (h - 92) * S), radius=12 * S, fill=INK if i != 1 else ORANGE)
            cx_, cy_ = w * S / 2, (h - 92) * S / 2 + 6 * S; p = 1 + 0.08 * math.sin(t * 6 + i)
            d.ellipse((cx_ - 40 * S * p, cy_ - 40 * S * p, cx_ + 40 * S * p, cy_ + 40 * S * p), fill=WHITE)
            d.polygon([(cx_ - 12 * S, cy_ - 22 * S), (cx_ - 12 * S, cy_ + 22 * S), (cx_ + 24 * S, cy_)], fill=INK if i != 1 else ORANGE)
            d.rounded_rectangle((20 * S, (h - 66) * S, (w - 20) * S, (h - 50) * S), radius=6 * S, fill=(215, 215, 210))
            d.rounded_rectangle((20 * S, (h - 66) * S, (20 + (w - 40) * clamp((t - t0) / 2.4)) * S, (h - 50) * S), radius=6 * S, fill=ORANGE)
            d.rounded_rectangle((20 * S, (h - 36) * S, (w - 70) * S, (h - 26) * S), radius=5 * S, fill=(215, 215, 210))
        layer_card((190, 330), card, ang + sway, (cx, 330 + dy), True, base)
    return base

# 3. «две недели» точки прогресса -> «закрытая ссылка в шапке профиля»: белая ссылка-карточка с иконкой
def link(t):
    base = paper(t).convert("RGBA"); d = ImageDraw.Draw(base)
    n = int(clamp(t / 2.0) * 14 + 0.2)
    for i in range(14):                                               # 14 точек = 2 недели
        x = 60 + i * 46; y = 130
        done = i < n; pop = back((t - i * 0.14) / 0.3) if done else 0
        r = 15 * (1 + (0.35 * (1 - clamp((t - i * 0.14 - 0.3) / 0.3)) if done else 0))
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=ORANGE if done else None, outline=INK, width=3 * S)
    u = back((t - 2.0) / 0.5)
    def bar(dr, w, h):
        dr.rounded_rectangle((0, 0, w * S, h * S), radius=30 * S, fill=WHITE)
        cx_, cy_ = 56 * S, h * S / 2                                   # иконка ссылки: два звена
        dr.rounded_rectangle((34 * S, (h / 2 - 12) * S, 66 * S, (h / 2 + 12) * S), radius=12 * S, outline=INK, width=6 * S)
        dr.rounded_rectangle((52 * S, (h / 2 - 12) * S, 84 * S, (h / 2 + 12) * S), radius=12 * S, outline=ORANGE, width=6 * S)
        dr.rounded_rectangle((120 * S, (h / 2 - 11) * S, 380 * S, (h / 2 + 11) * S), radius=11 * S, fill=(225, 225, 220))
        dr.rounded_rectangle((120 * S, (h / 2 - 11) * S, (120 + 260 * clamp((t - 2.3) / 1.2)) * S, (h / 2 + 11) * S), radius=11 * S, fill=ORANGE)
    if t > 2.0:
        layer_card((560, 110), bar, -3 + 1.5 * math.sin(t * 3), (360, 330 + (1 - u) * 160), True, base)
        # стрелка вверх к шапке профиля (прыгает)
        a = abs(math.sin(t * 5)) * 22; cx, cy = 360, 470 - a
        d = ImageDraw.Draw(base)
        pts = [(cx, cy - 56), (cx - 46, cy), (cx - 18, cy), (cx - 18, cy + 52), (cx + 18, cy + 52), (cx + 18, cy), (cx + 46, cy)]
        d.polygon([(x * S, y * S) for x, y in pts], fill=ORANGE)
    return base


# 4. «двухминутный рилс»: телефон с вертикальным видео, полоса времени и счётчик 2:00
def phone(t):
    base = paper(t).convert("RGBA")
    u = back((t - 0.05) / 0.5)
    def ph(d, w, h):
        d.rounded_rectangle((0, 0, w * S, h * S), radius=40 * S, fill=INK)
        d.rounded_rectangle((12 * S, 12 * S, (w - 12) * S, (h - 12) * S), radius=30 * S, fill=ORANGE)
        cx_, cy_ = w * S / 2, h * S / 2 - 20 * S; p = 1 + 0.08 * math.sin(t * 6)
        d.ellipse((cx_ - 44 * S * p, cy_ - 44 * S * p, cx_ + 44 * S * p, cy_ + 44 * S * p), fill=WHITE)
        d.polygon([(cx_ - 14 * S, cy_ - 24 * S), (cx_ - 14 * S, cy_ + 24 * S), (cx_ + 26 * S, cy_)], fill=ORANGE)
        d.rounded_rectangle((34 * S, (h - 62) * S, (w - 34) * S, (h - 48) * S), radius=7 * S, fill=(250, 170, 130))
        d.rounded_rectangle((34 * S, (h - 62) * S, (34 + (w - 68) * clamp(t / 2.3)) * S, (h - 48) * S), radius=7 * S, fill=WHITE)
    layer_card((250, 470), ph, -5 + 2 * math.sin(t * 2.5), (230, 330 + (1 - u) * 300), True, base)
    d = ImageDraw.Draw(base)
    sec = int(clamp(t / 2.3) * 120); txt = f"{sec // 60}:{sec % 60:02d}"
    d.rounded_rectangle((400 * S, 250 * S, 680 * S, 400 * S), radius=24 * S, fill=WHITE)
    d.text((540 * S, 325 * S), txt, font=font(100), fill=INK, anchor="mm")
    d.rounded_rectangle((400 * S, 420 * S, (400 + 280 * (0.5 + 0.5 * math.sin(t * 4))) * S, 436 * S), radius=8 * S, fill=ORANGE)
    return base

render("cta_free", 2.9, free)
render("cta_fan", 3.2, fan)
render("cta_link", 4.5, link)
render("cta_phone", 2.5, phone)
print("готово:", OUT)
