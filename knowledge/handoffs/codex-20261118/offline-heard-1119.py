"""Offline proof of story-layout slides, using the generated markup as copy and asset source."""
import importlib.util
import json
import math
import re
import sys
import tempfile
from html import unescape
from pathlib import Path
from urllib.parse import unquote, urlparse

from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont, ImageOps

root = Path.cwd()
sys.path.insert(0, str(root / 'tools'))
from carousel_contrast import measure
sys.path.insert(0, str(root / 'engine'))
from factory.carousel_critic import revision


def tokens(markup):
    markup = re.sub(r'</?b>', '', markup)
    accent = False
    for segment in re.split(r'(<em>|</em>|<br\s*/?>)', markup):
        if segment == '<em>':
            accent = True
        elif segment == '</em>':
            accent = False
        elif segment.startswith('<br'):
            yield '\n', accent
        else:
            for token in re.findall(r'\S+| +', unescape(segment)):
                yield token, accent


def wrap(markup, font, width):
    lines, line, used = [], [], 0
    for token, accent in tokens(markup):
        length = font.getlength(token)
        if token == '\n' or (not token.isspace() and used + length > width):
            while line and line[-1][0].isspace():
                line.pop()
            lines.append(line)
            line, used = [], 0
        if token != '\n' and (line or not token.isspace()):
            line.append((token, accent, length))
            used += length
    return lines + [line]


def source(uri):
    return Path(unquote(urlparse(uri).path)).resolve()


def photo(uri, size, position, contain=False, blur=False, upscale=False):
    with Image.open(source(uri)) as file:
        image = ImageOps.exif_transpose(file).convert('RGB')
    if max(hi - lo for lo, hi in image.getextrema()) < 5:
        raise ValueError(f'Empty image {uri}')
    if contain:
        if upscale:
            image = ImageOps.contain(image, size, Image.Resampling.LANCZOS)
        else:
            image.thumbnail(size, Image.Resampling.LANCZOS)
    else:
        image = ImageOps.fit(image, size, Image.Resampling.LANCZOS, centering=position)
    return image.filter(ImageFilter.GaussianBlur(18)) if blur else image


def render(directory, artwork, slide, markup, scratch):
    paper, mat, accent = re.search(r'--paper:(#[\da-f]+);--mat:(#[\da-f]+);--accent:(#[\da-f]+)', artwork).groups()
    title = re.search(r'<h2>(.*?)</h2>', markup)[1]
    paragraphs = re.findall(r'<p><span>(.*?)</span></p>', markup)
    heading = ImageFont.truetype(str(directory.parent / '04-zavod/src/fonts/Anticva-Regular.otf'), 60)
    copy = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 37)
    panel = ImageFont.truetype(str(directory.parent / '04-zavod/src/fonts/Anticva-Regular.otf'), 49)
    screen = ' studio-screen' in markup
    player = ' studio-screen player' in markup
    text_width = 430 if player else 952
    caption_blocks = [(wrap(title, heading, text_width), heading, 66, '#20252b', 18)]
    caption_blocks.extend((wrap(p, copy, text_width), copy, 56, '#25212a', 6) for p in paragraphs)
    text_height = sum(len(lines) * leading + gap for lines, _, leading, _, gap in caption_blocks)
    cover = 'class="story-page cover"' in markup
    bottom = 'class="story-page bottom' in markup
    visual_top = 70 if cover else 160 if bottom else 160 + text_height + 26
    text_top = 1280 - text_height if cover or bottom else 160
    visual_bottom = text_top - 26 if cover or bottom else 1280
    if screen:
        uri = re.search(r'<img src="([^"]+)"', markup)[1]
        with Image.open(source(uri)) as image:
            limit = (488, 900) if player else (952, 760)
            scale = min(limit[0] / image.width, limit[1] / image.height)
            height = round(image.height * scale)
        if player:
            visual_top = round(120 + (1160 - height) / 2)
            text_top = round(120 + (1160 - text_height) / 2)
        else:
            padding_top = 155 if bottom else 160
            top = round(padding_top + (1280 - padding_top - height - 34 - text_height) / 2)
            visual_top = top if bottom else top + text_height + 34
            text_top = top + height + 34 if bottom else top
        visual_bottom = visual_top + height
    height = visual_bottom - visual_top
    assert height > 250 and text_top >= 160 and text_top + text_height <= 1280
    canvas = Image.new('RGB', (1080, 1350), paper)
    draw = ImageDraw.Draw(canvas)
    if not screen:
        draw.rounded_rectangle((64, visual_top, 1015, visual_bottom - 1), radius=20, fill=mat)
    attrs = re.findall(r'<img ([^>]+)>', markup)
    if attrs:
        grid = 'class="grid"' in markup
        region_width = 488 if player else 952
        region = Image.new('RGB', (region_width, height), mat)
        for index, attr in enumerate(attrs):
            uri = re.search(r'src="([^"]+)"', attr)[1]
            pos = re.search(r'object-position:(\d+)% (\d+)%', attr)
            pos = tuple(int(v)/100 for v in pos.groups()) if pos else (.5, .5)
            split = 'class="visual split"' in markup
            contain = 'object-fit:contain' in attr or ('class="visual"' in markup and not grid) or (split and index == 1)
            width = (region_width - 6) // len(attrs) if grid else (region_width - 6) * (2 if index == 0 else 5) // 7 if split else region_width
            pic = photo(uri, (width, height), pos, contain, 'studio-portrait' in markup, upscale=True)
            offset = index * (width + 6) if grid else (0 if index == 0 else (region_width - 6) * 2 // 7 + 6) if split else 0
            region.paste(pic, (offset + (width - pic.width) // 2, (height - pic.height) // 2))
        if screen:
            canvas.paste(region, (528 if player else 64, visual_top))
        else:
            mask = Image.new('L', region.size)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, 951, height - 1), radius=20, fill=255)
            canvas.paste(region, (64, visual_top), mask)
    if 'class="outfit-logo"' in markup or ('class="logo"' in markup and 'note-panel' not in markup):
        x, y = 938, visual_bottom - 78
        draw.rounded_rectangle((x - 54, y - 54, x + 54, y + 54), radius=22, fill=paper)
        for i in range(12):
            angle = i * math.pi / 6
            end = 37 if i % 2 == 0 else 30
            line = [(x + r * math.sin(angle), y - r * math.cos(angle)) for r in (12, end)]
            draw.line(line, fill='#d97757', width=6)

    ranges = []
    def write(lines, font, leading, color, y, centered=False, left=64):
        for line in lines:
            x = (1080 - sum(part[2] for part in line)) / 2 if centered else left
            for string, highlighted, width in line:
                if string.strip():
                    fill = ('#ffcfac' if plated and font is copy else accent) if highlighted else color
                    box = draw.textbbox((x, y), string, font=font, anchor='lt')
                    assert box[0] >= 45 and box[2] <= 1035 and box[1] >= 160 and box[3] <= 1280, (slide, string, box)
                    draw.text((x, y), string, font=font, fill=fill, anchor='lt')
                    ranges.append(dict(text=string, x=box[0], y=box[1], right=box[2], bottom=box[3],
                                       fontSize=font.size, color=ImageColor.getrgb(fill)))
                x += width
            y += leading
        return y

    note = re.search(r'class="visual note-panel"><div data-block>(.*?)</div></div>', markup)
    if note and '<svg' in note[1]:
        mid = (visual_top + visual_bottom) / 2 - 75
        for i in range(12):
            angle = i * math.pi / 6
            start, end = 15, 46 if i % 2 == 0 else 37
            xy = lambda r: (540 + r * math.sin(angle), mid - r * math.cos(angle))
            draw.line((xy(start), xy(end)), fill='#d97757', width=7)
    bubbles = re.findall(r'<div class="bubble"[^>]*>(.*?)</div>', markup)
    bubble_blocks = [(wrap(b, copy, 794), i) for i, b in enumerate(bubbles)]
    bh = sum(46*len(lines)+42 for lines, _ in bubble_blocks) + 20*max(0,len(bubbles)-1)
    by = visual_top + (height-bh)//2
    for lines, i in bubble_blocks:
        draw.rounded_rectangle((100, by, 980, by+46*len(lines)+42), radius=20, fill='#fff9f7')
        by += 46*len(lines)+62
    plated = '.story-page .tb p span{background:transparent' not in artwork
    if plated:
        y = text_top
        for lines, font, leading, color, gap in caption_blocks:
            if font is copy:
                for index, line in enumerate(lines):
                    line_width = round(sum(part[2] for part in line))
                    top = y + index * leading
                    draw.rounded_rectangle((56, top-6, 76+line_width, top+42), radius=8, fill='#111111')
            y += len(lines) * leading + gap
    background = scratch / 'background.png'  
    canvas.save(background)
    y = text_top
    for lines, font, leading, color, gap in caption_blocks:
        paint = '#ffffff' if plated and font is copy else color
        y = write(lines, font, leading, paint, y) + gap
    if note:
        body = re.sub(r'<svg.*?</svg>', '', note[1])
        lines = wrap(body, panel, 810)
        y = (visual_top + visual_bottom - len(lines) * 62) / 2 + (42 if '<svg' in note[1] else 0)
        assert y >= visual_top and y + len(lines) * 62 <= visual_bottom
        write(lines, panel, 62, '#49262c', y, centered=True)
    by = visual_top + (height-bh)//2
    for lines, i in bubble_blocks:
        write(lines, copy, 46, '#25212a', by+21, left=125)
        by += 46*len(lines)+62
    output = directory / 'png'  / f'{slide:02}.png'
    canvas.save(output)
    with Image.open(output) as image:
        assert image.size == (1080, 1350)
        image.verify()
    result = measure(output, background, ranges)
    assert result['passed'], (slide, result)
    return {'slide': slide, 'errors': [], 'contrast': result}


for item in sys.argv[1:]:
    directory = Path(item).resolve()
    spec = importlib.util.spec_from_file_location('carousel', directory / 'build.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    def offline_render(destination, pages):
        for sub in ('html', 'png', 'qa'):
            (destination / sub).mkdir(exist_ok=True)
        proof = []
        with tempfile.TemporaryDirectory(prefix='carousel-proof-') as tmp:
            for i, markup in enumerate(pages, 1):
                css = module.B.CSS if hasattr(module, 'B') else sys.modules['heardlib'].B.CSS
                (destination / 'html' / f'{i:02}.html').write_text(
                    '<!doctype html><meta charset="utf-8"><style>' + css + '</style>' + markup
                )
                proof.append(render(destination, css, i, markup, Path(tmp)))
        (destination / 'review-policy.json').write_text('{"required":true,"contrast_required":true}\n')
        (destination / 'qa/offline-proof.json').write_text(json.dumps(
            {'renderer': 'Pillow offline proof, browser DOM check pending',
             'revision': revision(destination), 'slides': proof}, ensure_ascii=False, indent=2) + '\n')
        print(destination.name, len(pages), 'viewable PNGs, contrast and bounds passed')
    sys.modules['heardlib'].B.render = offline_render
    module.build(directory, module.items, module.__doc__)
