"""Generate crisp UI mockups and animated screen-walkthrough clips for dec02 rework."""
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
ASSETS = HERE / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
FONT_REG = ROOT / "engine/remotion/public/eden/Inter.ttf"
FONT_BOLD = ASSETS / "Montserrat.ttf"


def load_font(path, size, weight=None):
    f = ImageFont.truetype(str(path), size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except (ValueError, OSError):
            pass
    return f


def ff(*args):
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", *map(str, args)],
        check=True,
    )


def make_walkthrough(name, images, sec_per_slide=1.15, header_title="STUDIO"):
    """Build a smooth 1080x1920 animated UI walkthrough MP4 from screenshots."""
    out = ASSETS / f"{name}.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        f_title = load_font(FONT_BOLD, 34, "Bold")
        f_sub = load_font(FONT_REG, 24, "Medium")
        entries = []
        total_frames = round(len(images) * sec_per_slide * FPS)
        frames_per = max(1, round(sec_per_slide * FPS))
        for idx, (img_path, label) in enumerate(images):
            raw = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
            # Scale slightly larger than 1080x1920 for subtle pan/zoom
            for f_i in range(frames_per):
                t = f_i / max(1, frames_per - 1)
                bg = Image.new("RGB", (W, H), "#0e1116")
                # Fit screenshot nicely into a 980x1420 rounded viewport
                vw, vh = 980, 1460
                scale = max(vw / raw.width, vh / raw.height)
                # subtle smooth pan/zoom
                zoom = 1.0 + 0.05 * t
                rw = round(raw.width * scale * zoom)
                rh = round(raw.height * scale * zoom)
                scaled = raw.resize((rw, rh), Image.Resampling.LANCZOS)
                crop_x = min(max(0, round((rw - vw) * 0.5)), max(0, rw - vw))
                crop_y = min(max(0, round((rh - vh) * (0.15 + 0.55 * t))), max(0, rh - vh))
                view = scaled.crop((crop_x, crop_y, crop_x + vw, crop_y + vh))

                mask = Image.new("L", (vw, vh), 0)
                ImageDraw.Draw(mask).rounded_rectangle((0, 0, vw - 1, vh - 1), radius=32, fill=255)
                bg.paste(view, (50, 210), mask)

                draw = ImageDraw.Draw(bg)
                draw.rounded_rectangle((50, 120, 1030, 196), radius=20, fill="#171c24", outline="#2a3240", width=2)
                draw.ellipse((78, 148, 96, 166), fill="#ff5f56")
                draw.ellipse((106, 148, 124, 166), fill="#ffbd2e")
                draw.ellipse((134, 148, 152, 166), fill="#27c93f")
                draw.text((185, 157), f"{header_title}  ·  {label}", font=f_sub, fill="#cbd5e1", anchor="lm")

                # Animated cursor dot
                cx = round(260 + 540 * t)
                cy = round(420 + 380 * (0.5 + 0.3 * (idx % 2) - 0.25 * t))
                draw.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(57, 229, 8, 220), outline="#ffffff", width=3)

                frame_path = tdir / f"f-{idx:02d}-{f_i:03d}.png"
                bg.save(frame_path, compress_level=1)
                entries.append(frame_path)

        ffconcat = tdir / "list.ffconcat"
        ffconcat.write_text(
            "ffconcat version 1.0\n"
            + "".join(f"file '{p}'\nduration {1/FPS:.8f}\n" for p in entries)
            + f"file '{entries[-1]}'\n"
        )
        ff("-f", "concat", "-safe", "0", "-i", ffconcat, "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "fast", out)
    print("Built", out)


def card_base(title, subtitle, accent="#39E508"):
    im = Image.new("RGB", (W, H), "#0b0e14")
    d = ImageDraw.Draw(im)
    # Subtle top glow
    for y in range(420):
        c = round(24 * (1 - y / 420))
        d.line([(0, y), (W, y)], fill=(11 + c, 14 + c, 24 + round(c * 1.4)))
    f_badge = load_font(FONT_BOLD, 28, "Bold")
    f_title = load_font(FONT_BOLD, 56, "Bold")
    d.rounded_rectangle((64, 120, 64 + max(260, round(d.textlength(subtitle, font=f_badge)) + 48), 178), radius=28, fill="#14231a", outline=accent, width=2)
    d.text((88, 149), subtitle, font=f_badge, fill=accent, anchor="lm")
    d.text((64, 230), title, font=f_title, fill="#ffffff", anchor="lt")
    return im, d


def build_crm():
    im, d = card_base("CRM · Воронка заявок", "AI CRM SYSTEM", "#38bdf8")
    cols = [
        ("Новые лиды", "#38bdf8", [("Салон красоты · Бали", "70 000 ₽"), ("Эксперт по крипте", "95 000 ₽"), ("Студия дизайна", "55 000 ₽")]),
        ("В работе", "#a78bfa", [("Продюсер Reels", "120 000 ₽"), ("Бренд одежды", "80 000 ₽")]),
        ("Оплачено", "#39E508", [("Контент-завод", "140 000 ₽"), ("Автоворонка ТГ", "90 000 ₽")]),
    ]
    f_h = load_font(FONT_BOLD, 30, "Bold")
    f_t = load_font(FONT_REG, 26, "SemiBold")
    f_p = load_font(FONT_BOLD, 28, "Bold")
    for idx, (cname, col, cards) in enumerate(cols):
        x = 56 + idx * 328
        d.rounded_rectangle((x, 340, x + 308, 1500), radius=24, fill="#131822", outline="#232c3d", width=2)
        d.text((x + 22, 376), cname, font=f_h, fill=col, anchor="lt")
        for c_i, (ctitle, price) in enumerate(cards):
            y = 445 + c_i * 210
            d.rounded_rectangle((x + 18, y, x + 290, y + 180), radius=18, fill="#1b2230", outline="#2d384c", width=2)
            d.text((x + 34, y + 30), ctitle, font=f_t, fill="#f8fafc", anchor="lt")
            d.text((x + 34, y + 120), price, font=f_p, fill=col, anchor="lt")
    im.save(ASSETS / "crm-example.png")


def build_style_copy():
    im, d = card_base("Копирование стиля 1-в-1", "ПРОЦЕСС В СТУДИИ", "#39E508")
    f_lbl = load_font(FONT_BOLD, 34, "Bold")
    f_sm = load_font(FONT_REG, 28, "Medium")
    left_img = ImageOps.fit(Image.open(ROOT / "projects/bakaneva-case-published/dist/assets/original-00.jpg").convert("RGB"), (440, 760))
    right_img = ImageOps.fit(Image.open(ROOT / "projects/dadaria-reels/media/studio-shots-1119/plan.png").convert("RGB"), (440, 760))
    d.rounded_rectangle((56, 350, 516, 1260), radius=28, fill="#141923", outline="#2b3446", width=2)
    im.paste(left_img, (66, 420))
    d.text((286, 385), "1. Референс", font=f_lbl, fill="#94a3b8", anchor="mm")
    d.rounded_rectangle((564, 350, 1024, 1260), radius=28, fill="#141923", outline="#39E508", width=3)
    im.paste(right_img, (574, 420))
    d.text((794, 385), "2. Наша сборка", font=f_lbl, fill="#39E508", anchor="mm")
    d.rounded_rectangle((56, 1300, 1024, 1460), radius=24, fill="#151b26", outline="#2a3345", width=2)
    d.text((540, 1380), "Скачала → разобрала ритм и шрифты → собрала кодом", font=f_sm, fill="#e2e8f0", anchor="mm")
    im.save(ASSETS / "style-copy-example.png")


def build_gpt_chat():
    im, d = card_base("Продюсер в ChatGPT", "CHATGPT · КРЕАТИВ И СМЫСЛЫ", "#10a37f")
    msgs = [
        (False, "Мне нужен ролик с историей: монтажёр остался без работы, потому что всё делает ИИ. Как удержать смысл?"),
        (True, "Хук: «Мой монтажёр хочет занять у меня деньги — Claude лишил её работы».\n\n1. Покажи провал: заигралась в копирование стилей → 0 смысла.\n2. Покажи систему: Студия + боты + отчёт в ТГ."),
        (False, "Огонь! Снимаю прямо сейчас."),
    ]
    f_name = load_font(FONT_BOLD, 28, "Bold")
    f_msg = load_font(FONT_REG, 34, "Medium")
    y = 350
    for is_gpt, txt in msgs:
        box_x0 = 64 if is_gpt else 160
        box_x1 = 920 if is_gpt else 1016
        fill = "#162620" if is_gpt else "#1e2430"
        outline = "#10a37f" if is_gpt else "#334155"
        lines = []
        for para in txt.split("\n"):
            words = para.split()
            cur = ""
            for w in words:
                test = (cur + " " + w).strip()
                if d.textlength(test, font=f_msg) > (box_x1 - box_x0 - 64):
                    lines.append(cur)
                    cur = w
                else:
                    cur = test
            lines.append(cur)
        h = 90 + len(lines) * 46
        d.rounded_rectangle((box_x0, y, box_x1, y + h), radius=26, fill=fill, outline=outline, width=2)
        d.text((box_x0 + 30, y + 26), "ChatGPT · Продюсер" if is_gpt else "Даша", font=f_name, fill="#10a37f" if is_gpt else "#94a3b8", anchor="lt")
        for li, ln in enumerate(lines):
            d.text((box_x0 + 30, y + 72 + li * 46), ln, font=f_msg, fill="#f8fafc", anchor="lt")
        y += h + 28
    im.save(ASSETS / "gpt-chat.png")


def build_montage_process():
    im, d = card_base("Автоматический монтаж", "СТУДИЯ · СБОРКА И РЕНДЕР", "#39E508")
    shot = ImageOps.fit(Image.open(ROOT / "projects/dadaria-reels/media/studio-shots-1119/ready.png").convert("RGB"), (952, 820))
    d.rounded_rectangle((64, 340, 1016, 1180), radius=28, fill="#161c26", outline="#39E508", width=3)
    im.paste(shot, (64, 340))
    f_step = load_font(FONT_BOLD, 32, "Bold")
    steps = ["✓  Вырезаны паузы", "✓  Субтитры + акценты", "✓  Вставки по таймкоду", "✓  Проверка 88/100 → В «Мне»"]
    for idx, st in enumerate(steps):
        y = 1220 + idx * 78
        d.rounded_rectangle((64, y, 1016, y + 64), radius=16, fill="#151b25", outline="#283244", width=2)
        d.text((94, y + 32), st, font=f_step, fill="#39E508" if idx == 3 else "#e2e8f0", anchor="lm")
    im.save(ASSETS / "montage-process.png")


def build_publishing_screen():
    im, d = card_base("Автовыкладка в соцсети", "METRICOOL · РАСПИСАНИЕ", "#38bdf8")
    rows = [
        ("10:17", "Я не программист", "TT + YT + FB", "Вышло ✓", "#39E508"),
        ("12:33", "Парадокс с нейросетями", "TT + YT", "Вышло ✓", "#39E508"),
        ("15:00", "Вещи, которые бесят", "TT + YT", "Вышло ✓", "#39E508"),
        ("23:13", "Это видео для вас", "TT + YT + FB", "Вышло ✓", "#39E508"),
        ("Завтра", "Не умею сопротивляться", "TT + YT + FB", "В очереди", "#38bdf8"),
    ]
    f_t = load_font(FONT_BOLD, 32, "Bold")
    f_s = load_font(FONT_REG, 28, "Medium")
    for idx, (tm, title, nets, st, col) in enumerate(rows):
        y = 360 + idx * 190
        d.rounded_rectangle((64, y, 1016, y + 160), radius=24, fill="#131924", outline="#273246", width=2)
        d.text((96, y + 48), f"{tm}  ·  {title}", font=f_t, fill="#ffffff", anchor="lm")
        d.text((96, y + 108), nets, font=f_s, fill="#94a3b8", anchor="lm")
        d.text((984, y + 80), st, font=f_t, fill=col, anchor="rm")
    im.save(ASSETS / "publishing-screen.png")


def build_weekly_analytics():
    im, d = card_base("Недельная аналитика", "25.11 – 01.12 · TIKTOK", "#a78bfa")
    f_num = load_font(FONT_BOLD, 88, "Bold")
    f_lbl = load_font(FONT_REG, 28, "Medium")
    f_row = load_font(FONT_BOLD, 30, "Bold")
    stats = [("18", "роликов"), ("4 691", "просмотров"), ("322", "медиана")]
    for i, (val, lbl) in enumerate(stats):
        x = 64 + i * 324
        d.rounded_rectangle((x, 350, x + 300, 560), radius=24, fill="#141a26", outline="#2a3448", width=2)
        d.text((x + 150, 435), val, font=f_num, fill="#39E508" if i == 1 else "#ffffff", anchor="mm")
        d.text((x + 150, 515), lbl, font=f_lbl, fill="#94a3b8", anchor="mm")
    d.text((64, 620), "Топ роликов за неделю:", font=f_row, fill="#cbd5e1", anchor="lt")
    tops = [
        ("1. Сервис, который знает о тебе всё", "649 просм."),
        ("2. У меня начали заканчиваться деньги", "450 просм."),
        ("3. Ищем звёзд на продвижение", "443 просм."),
    ]
    for i, (t, v) in enumerate(tops):
        y = 690 + i * 165
        d.rounded_rectangle((64, y, 1016, y + 135), radius=22, fill="#151c28", outline="#29344a", width=2)
        d.text((96, y + 67), t, font=f_row, fill="#f8fafc", anchor="lm")
        d.text((984, y + 67), v, font=f_row, fill="#39E508", anchor="rm")
    im.save(ASSETS / "weekly-analytics.png")


def build_tg_bot_report():
    im, d = card_base("Ночной отчёт в Telegram", "TELEGRAM BOT · ИТОГ ДНЯ", "#38bdf8")
    d.rounded_rectangle((64, 340, 1016, 1380), radius=30, fill="#17212b", outline="#2b5278", width=3)
    lines = [
        ("● Итог дня 01.12", "#38bdf8", True),
        ("", "#ffffff", False),
        ("▸ TikTok: вышло 6 роликов", "#ffffff", True),
        ("— 3 лайфхака для Claude Code", "#93c5fd", False),
        ("— Я всегда хейтила автоматизации", "#93c5fd", False),
        ("— Парадокс: работы стало больше", "#93c5fd", False),
        ("", "#ffffff", False),
        ("▸ YouTube: 6  ·  Facebook: 4", "#ffffff", True),
        ("▸ Threads: вышло 3 поста", "#ffffff", True),
        ("", "#ffffff", False),
        ("★ За неделю по гипотезам:", "#39E508", True),
        ("• Нейросети/сервис — 649 просм. (топ)", "#e2e8f0", False),
        ("• Личная история — 450 просм.", "#e2e8f0", False),
        ("• Медиана недели: 322 просм./ролик", "#94a3b8", False),
    ]
    f_b = load_font(FONT_BOLD, 34, "Bold")
    f_r = load_font(FONT_REG, 31, "Medium")
    y = 390
    for txt, col, bold in lines:
        if txt:
            d.text((104, y), txt, font=f_b if bold else f_r, fill=col, anchor="lt")
        y += 58 if txt else 26
    im.save(ASSETS / "tg-bot-report.png")


def main():
    make_walkthrough(
        "studio-walkthrough",
        [
            (ROOT / "projects/dadaria-reels/media/studio-shots-1119/home.png", "Главная"),
            (ROOT / "projects/dadaria-reels/media/studio-shots-1119/board.png", "Задачи и идеи"),
            (ROOT / "projects/dadaria-reels/media/studio-shots-1119/plan.png", "План"),
            (ROOT / "projects/dadaria-reels/media/studio-shots-1119/ready.png", "Готовые"),
        ],
        sec_per_slide=1.15,
        header_title="КОНТЕНТ-СТУДИЯ",
    )
    make_walkthrough(
        "site-walkthrough",
        [
            (ROOT / "engine/remotion/public/assets/talk/site1.jpg", "Главная экрана"),
            (ROOT / "engine/remotion/public/assets/talk/portfolio-hero.jpg", "Кейсы"),
            (ROOT / "projects/bakaneva-case-published/dist/assets/viral-trio.jpg", "Охваты 1.1M+"),
            (ROOT / "projects/bakaneva-case-published/dist/assets/table-funnel.jpg", "Воронка"),
        ],
        sec_per_slide=1.15,
        header_title="BAKANEVA.SITE",
    )
    build_crm()
    build_style_copy()
    build_gpt_chat()
    build_montage_process()
    build_publishing_screen()
    build_weekly_analytics()
    build_tg_bot_report()
    print("All UI mockups & walkthroughs built!")


if __name__ == "__main__":
    main()
