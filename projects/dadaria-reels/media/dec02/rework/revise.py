"""Apply the 2–3 December Studio feedback to the six original timelines."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from render import DOWNLOADS, FPS, H, ROOT, TITLE_FONT, W, ff

PUBLIC = ROOT / "engine/remotion/public"
TALK = PUBLIC / "assets/talk"
MOVIES = Path.home() / "Movies/Ролики"
UGC = MOVIES / "UGC"
STUDIO = ROOT / "projects/dadaria-reels/carousels/04-zavod/src/studio.png"
STUDIO_PLAN = ROOT / "projects/dadaria-reels/media/studio-shots-1119/plan.png"
CASE = ROOT / "projects/bakaneva-case-published/dist/assets"
ASSETS = HERE / "assets"
SFX = ROOT / "library/sfx"
BOT = DOWNLOADS / "IMG_1747.MOV"
FONT = ASSETS / "Montserrat.ttf"
CHATGPT = PUBLIC / "etot/shoot-23-11-r4-01/logo-chatgpt.jpg"
CLAUDE = PUBLIC / "etot/shoot-23-11-r4-01/logo-claude.jpg"

EDITS = {
    "timochko": {
        "title": "До чего докатились —\nрешаем конфликты\nчерез Клод",
        "title_size": 63,
        "stories": [(2.0, 3.75, 1), (6.0, 7.75, 3), (9.75, 11.5, 2)],
        "music": MOVIES / "музыка-варианты/comical.mp3",
    },
    "ai-2027": {
        "compare": [
            (3.9, 7.65, 0), (7.65, 11.45, 1),
            (11.9, 16.35, 0), (16.35, 20.8, 1),
            (21.2, 25.25, 0), (25.25, 30.0, 1),
        ],
        "shots": [
            (4.15, 7.50, ASSETS / "designer.jpg"),
            (7.80, 9.60, TALK / "site1.jpg"),
            (9.60, 11.60, CASE / "dasha-working.jpg"),
        ],
        "badges": [
            (9.1, 11.6, CHATGPT, 856, 1120),
            (14.1, 16.45, "amoCRM", 856, 1000),
            (15.25, 16.45, "Salebot", 856, 1160),
            (26.45, 29.25, CLAUDE, 856, 1070),
        ],
        "moving": [
            (16.50, 20.80, ASSETS / "studio-walkthrough.mp4", 0.0, "full"),
            (22.45, 24.75, UGC / "paradoks-draft3.mp4", 30.57, "archive-wide"),
            (26.60, 30.10, UGC / "ugc2-draft4.mp4", 12.0, "archive"),
        ],
        "texts": [
            (30.50, 32.75, "ПОЛЬЗУЮТСЯ\nЭТИМ МЕТОДОМ", 540, 420, 74, "#39E508"),
        ],
    },
    "claude-code": {
        "title": "Выучите это,\nчтобы оставаться\nактуальными",
        "title_size": 68,
        "labels": [(4.75, 5.54, "Тильда"), (5.54, 6.85, "Разработчик")],
        "texts": [
            (6.88, 8.15, "Claude", 540, 310, 96, "#ffffff"),
            (8.15, 9.15, "Claude Code", 540, 310, 96, "#39E508"),
            (28.30, 30.00, "Claude Code", 580, 355, 86, "#39E508"),
        ],
        "shots": [
            (16.00, 18.80, TALK / "portfolio-hero.jpg"),
            (19.50, 23.00, TALK / "kp.jpg"),
            (40.10, 41.90, ASSETS / "crm-example.png"),
            (41.90, 43.20, TALK / "site1.jpg"),
            (43.20, 44.80, STUDIO_PLAN),
        ],
        "badges": [(26.0, 29.0, CLAUDE, 856, 1060)],
        "moving": [
            (9.40, 14.00, ASSETS / "site-walkthrough.mp4", 0.0, "full"),
            (32.50, 35.50, UGC / "ugc2-draft4.mp4", 5.80, "archive"),
            (38.20, 40.10, UGC / "paradoks-draft3.mp4", 34.2, "archive"),
        ],
    },
    "bot-button": {
        "title": "Бот не даёт\nнаписать бывшему",
        "moving": [(28.3, 32.05, BOT, 11.3, "bot")],
    },
    "emotion-bot": {
        "title": "Программирую свою\nпсихику через\nнейросети",
        "title_size": 68,
        "title_to": 4.8,
        "labels": [(46.25, 48.65, "Во-первых"), (66.5, 68.9, "Во-вторых"), (77.0, 79.4, "В-третьих")],
        "full_shots": [
            (6.00, 9.50, ASSETS / "meme-claude-fail.jpg"),
            (19.20, 22.80, ASSETS / "meme-ex-text.jpg"),
            (37.50, 40.80, ASSETS / "psychologist.jpg"),
            (40.80, 43.60, ASSETS / "friends-no-reply.jpg"),
            (60.50, 64.50, ASSETS / "meme-empty-reels.jpg"),
            (66.80, 71.80, ASSETS / "mirror-chan.jpg"),
            (85.50, 90.00, ASSETS / "mirror-chan.jpg"),
        ],
        "moving": [
            (15.00, 19.00, ASSETS / "mirror-chat.mp4", 0.0, "full"),
            (23.00, 27.00, BOT, 11.35, "full"),
            (47.00, 51.00, ASSETS / "mirror-tracking.mp4", 0.0, "full"),
            (72.00, 75.50, ASSETS / "mirror-evening.mp4", 0.0, "full"),
            (90.50, 94.50, ASSETS / "mirror-patterns.mp4", 0.0, "full"),
            (98.00, 102.00, UGC / "ugc2-draft4.mp4", 6.15, "archive"),
        ],
    },
    "content-factory": {
        "shots": [
            (6.80, 9.80, CASE / "dasha-working.jpg"),
            (16.90, 23.80, ASSETS / "style-copy-example.png"),
            (25.50, 29.80, ASSETS / "meme-empty-reels.jpg"),
            (31.20, 36.20, ASSETS / "meme-gpt-helper.jpg"),
            (37.50, 42.30, ASSETS / "meme-claude-fail.jpg"),
            (43.30, 48.00, ASSETS / "gpt-chat.png"),
            (51.20, 52.80, CASE / "dasha-filming.jpg"),
            (52.80, 54.90, ASSETS / "montage-process.png"),
            (54.90, 56.70, ASSETS / "publishing-screen.png"),
            (56.70, 58.30, ASSETS / "weekly-analytics.png"),
            (62.50, 65.20, CASE / "dasha-working.jpg"),
            (66.20, 73.80, ASSETS / "tg-bot-report.png"),
        ],
        "badges": [(40.0, 42.8, CLAUDE, 856, 940), (43.7, 46.5, CHATGPT, 856, 1050)],
        "sfx": [
            (6.80, SFX / "whoosh/sfx-1489.mp3", -16),
            (16.90, SFX / "transition/sfx-166.mp3", -16),
            (25.50, SFX / "hit/sfx-788.mp3", -17),
            (31.20, SFX / "magic/sfx-2350.mp3", -16),
            (37.50, SFX / "alert/sfx-2357.mp3", -17),
            (43.30, SFX / "whoosh/sfx-1491.mp3", -16),
            (52.80, SFX / "transition/sfx-2290.mp3", -16),
            (54.90, SFX / "whoosh/sfx-1492.mp3", -16),
            (56.70, SFX / "magic/sfx-2344.mp3", -16),
            (66.20, SFX / "alert/sfx-2354.mp3", -16),
        ],
    },
}


def frames_file(temp, name, entries, total):
    items = temp / f"{name}.ffconcat"
    blank = entries[0][2]
    cursor, lines = 0, []
    for start, end, path in entries:
        a, b = max(cursor, round(start * FPS)), round(end * FPS)
        if b <= a:
            continue
        if a > cursor:
            lines.append((blank, a - cursor))
        lines.append((path, b - a))
        cursor = b
    if round(total * FPS) > cursor:
        lines.append((blank, round(total * FPS) - cursor))
    items.write_text(
        "ffconcat version 1.0\n"
        + "".join(f"file '{p}'\noption framerate {FPS}\nduration {n/FPS:.8f}\n" for p, n in lines)
        + f"file '{blank}'\noption framerate {FPS}\n"
    )
    return items


def text(draw, value, pos, font, size, max_width=900, color="white"):
    face = ImageFont.truetype(str(font), size)
    if font == FONT:
        face.set_variation_by_name("SemiBold")
    while draw.textlength(value, font=face) > max_width:
        size -= 2
        face = ImageFont.truetype(str(font), size)
        if font == FONT:
            face.set_variation_by_name("SemiBold")
    draw.text(pos, value, font=face, fill=color, anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 190))


def caption_track(temp, caps, total):
    top = 1000
    shade = Image.new("RGBA", (W, H - top))
    alpha = Image.new("L", (1, H - top))
    alpha.putdata([round(139 * min(1.0, (i / 500) ** 1.35)) for i in range(H - top)])
    shade.putalpha(alpha.resize(shade.size))
    blank = temp / "shade.png"
    shade.save(blank)
    entries = [(0, 0, blank)]
    for i, (a, b, line) in enumerate(caps):
        image = shade.copy()
        text(ImageDraw.Draw(image), line, (W // 2 - 15, 1345 - top), FONT, 49, 835)
        path = temp / f"cap-{i:03d}.png"
        image.save(path, compress_level=2)
        entries.append((a, b, path))
    return frames_file(temp, "caption", entries, total)


def card(image, src, center=(540, 720), box=(910, 880), instagram=False):
    src = ImageOps.exif_transpose(Image.open(src)).convert("RGBA")
    if instagram:
        src = src.crop((0, round(src.height * 0.07), src.width, round(src.height * 0.89)))
    scale = min(box[0] / src.width, box[1] / src.height)
    src = src.resize((round(src.width * scale), round(src.height * scale)), Image.Resampling.LANCZOS)
    x, y = center[0] - src.width // 2, center[1] - src.height // 2
    mask = Image.new("L", src.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, src.width - 1, src.height - 1), radius=23, fill=255)
    image.paste(src, (x, y), mask)


def graphics_track(temp, spec, title, total):
    cues = []
    if title:
        cues.append((0, spec.get("title_to", 2.4), "title", title))
    cues.extend((a, b, "labels", name) for a, b, name in spec.get("labels", []))
    cues.extend((a, b, "compare", side) for a, b, side in spec.get("compare", []))
    cues.extend((a, b, "shots", path) for a, b, path in spec.get("shots", []))
    cues.extend((a, b, "full_shots", path) for a, b, path in spec.get("full_shots", []))
    cues.extend((a, b, "badges", (asset, x, y)) for a, b, asset, x, y in spec.get("badges", []))
    cues.extend((a, b, "stories", i) for a, b, i in spec.get("stories", []))
    cues.extend((a, b, "texts", (val, x, y, sz, col)) for a, b, val, x, y, sz, col in spec.get("texts", []))
    edges = sorted({0, total} | {t for a, b, *_ in cues for t in (a, b)})
    blank = temp / "graphics-blank.png"
    Image.new("RGBA", (W, H)).save(blank)
    entries = [(0, 0, blank)]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        active = [(kind, payload) for t0, t1, kind, payload in cues if t0 <= a < t1]
        if not active:
            continue
        full_bleed = next((asset for kind, asset in active if kind == "full_shots"), None)
        full = next((asset for kind, asset in active if kind == "shots"), None)
        if full_bleed:
            with Image.open(full_bleed) as source:
                asset = ImageOps.exif_transpose(source).convert("RGB")
            im = ImageOps.fit(asset, (W, H), method=Image.Resampling.LANCZOS).convert("RGBA")
        elif full:
            with Image.open(full) as source:
                asset = ImageOps.exif_transpose(source).convert("RGB")
            background = ImageOps.fit(asset, (W, H)).filter(ImageFilter.GaussianBlur(72))
            im = Image.blend(background, Image.new("RGB", (W, H), "#131715"), 0.68).convert("RGBA")
            card(im, full, (540, 780), (1000, 1000))
        else:
            im = Image.new("RGBA", (W, H))
        if any(kind in ("labels", "compare") or (kind == "title" and "title" in spec) for kind, _ in active) and not (full or full_bleed):
            top_fade = Image.new("L", (1, H))
            top_fade.putdata([round(122 * max(0, 1 - row / 525)) for row in range(H)])
            im.putalpha(top_fade.resize(im.size))
        draw = ImageDraw.Draw(im)
        for kind, payload in active:
            if kind == "title":
                size = spec.get("title_size", 84)
                for n, line in enumerate(payload.splitlines()):
                    text(draw, line, (540, 151 + (size + 8) * n), TITLE_FONT, size, 920)
            elif kind == "labels":
                text(draw, payload, (540, 305), TITLE_FONT, 94, 920)
            elif kind == "texts":
                val, x, y, sz, col = payload
                lines = val.splitlines()
                for n, line in enumerate(lines):
                    text(draw, line, (x, y + (sz + 10) * n), TITLE_FONT, sz, 920, col)
            elif kind == "compare":
                for j, label in enumerate(("До", "После")):
                    x = 270 + j * 540
                    text(draw, label, (x, 214), TITLE_FONT, 70, 410, "#ffffff" if j == payload else "#bfc1c0")
                    if j == payload:
                        draw.rounded_rectangle((x - 100, 268, x + 100, 275), radius=3, fill="#f1eee5")
            elif kind == "stories":
                card(im, HERE.parent / "stories" / f"timochko-{payload}.jpeg", (540, 690), (590, 1120), True)
            elif kind == "badges":
                asset, x, y = payload
                if isinstance(asset, str):
                    draw.rounded_rectangle((x - 140, y - 49, x + 140, y + 49), radius=21, fill="#f3f0eb")
                    text(draw, asset, (x, y), FONT, 42, 242, "#202a29")
                else:
                    card(im, asset, (x, y), (245, 205))
        path = temp / f"graphics-{i:03d}.png"
        im.save(path, compress_level=2)
        entries.append((a, b, path))
    return frames_file(temp, "graphics", entries, total)


def run(slug):
    spec = EDITS[slug]
    original = json.loads((HERE.parent / f"{slug}.json").read_text())
    timing = json.loads((HERE.parent / "mp4" / f"{slug}.timing.json").read_text())
    total = max(pos + b - a for cut in timing["cuts"].values() for a, b, pos in cut)
    title = spec.get("title", original.get("title"))
    cut_list = HERE / "cuts" / slug / "cuts.txt"
    out = HERE / "mp4" / f"{slug}-v4.mp4"
    out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="dec02-rework-") as directory:
        temp = Path(directory)
        caps = timing["captions"]
        args = [
            "-threads", 2, "-f", "concat", "-safe", 0, "-i", cut_list,
            "-threads", 1, "-f", "concat", "-safe", 0, "-i", caption_track(temp, caps, total),
            "-threads", 1, "-f", "concat", "-safe", 0, "-i", graphics_track(temp, spec, title, total),
        ]
        blur = spec.get("stories", [])
        filters = ["[0:v]setpts=PTS-STARTPTS[raw]"]
        base = "raw"
        if blur:
            ranges = "+".join(f"between(t,{a},{b})" for a, b, _ in blur)
            filters.append(f"[raw]gblur=sigma=8:steps=1:enable='{ranges}'[soft]")
            base = "soft"
        for index, (a, b, path, start, kind) in enumerate(spec.get("moving", []), 3):
            args += ["-threads", 1, "-ss", start, "-t", f"{b - a:.3f}", "-i", path]
            transform = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
            if kind == "archive":
                transform = "crop=iw:trunc(ih*0.68/2)*2:0:0," + transform
            if kind in {"archive-wide", "archive-top"}:
                height = "0.68" if kind == "archive-top" else "0.735"
                top = "36" if kind == "archive-top" else "72"
                transform = (
                    f"crop=iw:trunc(ih*{height}/2)*2:0:0,scale=1080:-2,"
                    f"pad=1080:1920:0:{top}:color=0x151917,setsar=1"
                )
            filters.append(f"[{index}:v]{transform},fps=30,setpts=PTS-STARTPTS+{a}/TB[m{index}]")
            filters.append(f"[{base}][m{index}]overlay=enable='gte(t,{a})*lt(t,{b})':eof_action=pass[v{index}]")
            base = f"v{index}"
        filters.append(f"[{base}][2:v]overlay=eof_action=pass[g]")
        filters.append("[g][1:v]overlay=y=1000:eof_action=pass[v]")

        voice = "loudnorm=I=-14:TP=-1.5:LRA=8,aformat=sample_rates=48000:channel_layouts=mono"
        next_idx = 3 + len(spec.get("moving", []))
        sfx_list = spec.get("sfx", [])
        if (music := spec.get("music")):
            args += ["-stream_loop", -1, "-i", music]
            filters += [
                f"[0:a]{voice}[voice]",
                f"[{next_idx}:a]aformat=sample_rates=48000:channel_layouts=mono,volume=-28dB,afade=t=in:d=0.35,afade=t=out:st={total - 0.7:.2f}:d=0.7[bed]",
                "[voice][bed]amix=inputs=2:duration=first:normalize=0[a]",
            ]
            mapping = ["-map", "[a]"]
        elif sfx_list:
            filters.append(f"[0:a]{voice}[voice]")
            mix_inputs = ["[voice]"]
            for s_i, (st, spath, db) in enumerate(sfx_list):
                idx = next_idx + s_i
                args += ["-i", spath]
                ms = max(0, round(st * 1000))
                filters.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=mono,volume={db}dB,adelay={ms}|{ms}[sfx{s_i}]")
                mix_inputs.append(f"[sfx{s_i}]")
            filters.append(f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:normalize=0[a]")
            mapping = ["-map", "[a]"]
        else:
            mapping = ["-map", "0:a", "-af", voice]

        partial = temp / "final.mp4"
        ff(
            *args, "-filter_complex_threads", 2, "-filter_complex", ";".join(filters),
            "-map", "[v]", *mapping, "-t", f"{total:.8f}",
            "-c:v", "libx264", "-crf", 19, "-preset", "superfast", "-threads", 3,
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", partial,
        )
        shutil.move(partial, out)

    inserts = [{"from": a, "to": b, "kind": "full", "src": str(p)} for a, b, p in spec.get("shots", [])]
    inserts.extend({"from": a, "to": b, "kind": "full", "src": str(p)} for a, b, p in spec.get("full_shots", []))
    inserts.extend({"from": a, "to": b, "kind": "window", "src": str(p), "x": x, "y": y} for a, b, p, x, y in spec.get("badges", []))
    inserts.extend({"from": a, "to": b, "kind": "window", "src": f"stories/timochko-{i}.jpeg"} for a, b, i in spec.get("stories", []))
    inserts.extend({"from": a, "to": b, "kind": "full", "src": str(p), "own": True} for a, b, p, *_ in spec.get("moving", []))
    report = {
        "capFont": "montserrat", "capY": 0.70, "capBack": "dark", "capMode": "phrase-small",
        "captions": [{"from": a, "to": b, "small": s} for a, b, s in caps], "inserts": inserts,
    }
    if title:
        report["title"] = {"text": title, "to": spec.get("title_to", 2.4)}
    if (music := spec.get("music")):
        report.update(music=str(music), music_db=-28)
    out.with_suffix(".studio.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(slug, round(total, 2), out, flush=True)


if __name__ == "__main__":
    run(sys.argv[1])
