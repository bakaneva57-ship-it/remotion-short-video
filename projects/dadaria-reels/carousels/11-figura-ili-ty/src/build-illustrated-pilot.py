#!/usr/bin/env python3
"""Сборка карусели. Передайте --html-only для подготовки HTML без Chrome."""
import argparse
import json
import sys
from html import escape
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story

POOL = D.parent.parent / 'media/photo-pool/export-1119/jpg'
palette('#fff7f3', '#eee1de', '#923d60', '#ffc2d9')
B.CSS += """
.story-page .visual{flex:1 1 0;min-height:0;overflow:hidden}
.story-page .visual img{object-fit:cover;object-position:center 38%}
.story-page.copy-only .tb{margin:auto 0}
.visual.art{display:flex;flex-direction:column;justify-content:center;align-items:center;gap:34px;
 background:#f6e6e8;border-radius:28px;padding:60px;font-family:"Helvetica Neue",Arial,sans-serif;color:#2b1d24}
.art .big{font:400 190px/1 Anticva,Georgia,serif;color:#923d60;letter-spacing:-4px}
.art .lbl{font-size:40px;font-weight:600;color:#5a434b}
.art .row{display:flex;gap:28px;width:100%}
.art .stat{flex:1;background:#fffaf6;border-radius:24px;padding:34px 30px;text-align:center}
.art .stat b{display:block;font:400 92px/1.05 Anticva,Georgia,serif;color:#923d60}
.art .stat span{font-size:32px;font-weight:600;color:#5a434b}
.art .stat.zero b{color:#6e565d}
.art .dots{display:grid;grid-template-columns:repeat(12,1fr);gap:14px;width:100%}
.art .dots i{aspect-ratio:1;border-radius:50%;background:#dcc3c9}
.art .dots i.on{background:#923d60;box-shadow:0 0 0 6px #ffc2d9}
.art .quote{background:#fffaf6;border-radius:28px;padding:50px 54px;font:400 64px/1.2 Anticva,Georgia,serif;color:#5a2a3e;text-align:center}
.visual.art.dark{background:#5a2a3e}
.art.dark .dots i{background:#7c4a5e}
.art .dots.dead i{opacity:1}
.art.dark .quote{background:#fff3f6}
.art .cta{background:#923d60;color:#fff;border-radius:999px;padding:30px 60px;font-size:48px;font-weight:700}
"""

def art(inner):
    return '<figure class="visual art">' + inner + '</figure>'

def stats(*items):
    return '<div class="row">' + ''.join(
        f'<div class="stat{" zero" if z else ""}"><b>{n}</b><span>{l}</span></div>' for n, l, z in items) + '</div>'

def quote(text):
    return f'<div class="quote">«{text}»</div>'

def dots(on=(), dead=False):
    cls = ' dead' if dead else ''
    return f'<div class="dots{cls}">' + ''.join('<i class="on"></i>' if k in on else '<i></i>' for k in range(48)) + '</div>'

ART = {
 'Знакомая': art('<div class="big">100 000</div><div class="lbl">подписчиков</div>'),
 'Цифра': art(dots(dead=True) + quote('Ну, просто они мёртвые.')).replace('visual art', 'visual art dark', 1),
 'Личный опыт': art('<div class="big" style="color:#ffc2d9">5 млн</div>' + quote('Но это не давало мне реальных связей.')).replace('visual art', 'visual art dark', 1),
 'Меньше людей': art('<div class="big">3 000</div><div class="lbl">подписчиков</div>' + dots((5, 18, 31, 40))
   + '<div class="lbl">несколько человек, с кем доверие</div>'),
 'Подписка': art(dots(tuple(range(0, 48, 3))) + '<div class="cta">Подписывайся</div>'),
}

SLIDES = [('Выбор', '100 тысяч на фигуру или 3 тысячи на тебя?', [], 'IMG_8774'),
 ('Знакомая',
  'У меня была знакомая, у которой 100 000 подписчиков.',
  ['Красивые фотки, но сексуализированные. Она рассказывала, что подписчики приходят только на '
   'такой контент, а на другой не приходят.'],
  None),
 ('Цифра',
  'У тебя цифра висит, ты считаешь себя крутым.',
  ['Но если ты не выстраиваешь с ними отношения, не общаешься с ними, эта цифра особо ничего не '
   'значит.'],
  None),
 ('Личный опыт',
  'У меня аккаунт имел охват в месяц.',
  [],
  None),
 ('Меньше людей',
  'А теперь представь: 3 тысячи подписчиков.',
  ['Пусть даже это будет несколько человек, с кем ты выстраиваешь доверие.'],
  None),
 ('Подписка',
  'Я рассказываю, как это делать и вообще, что я делаю.',
  [],
  None)]


def pages():
    for step, title, paragraphs, photo in SLIDES:
        visual = screen(POOL / f'{photo}.jpg') if photo else ART[step]
        page = story(visual, escape(title), [escape(p) for p in paragraphs],
                     order='cover' if step == SLIDES[0][0] else 'top')
        yield page, step


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, default=D)
    parser.add_argument('--html-only', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    items = list(pages())
    if not args.html_only:
        build(output, items, __doc__)
        return
    html_dir = output / 'html'
    html_dir.mkdir(exist_ok=True)
    for i, (page, _) in enumerate(items, 1):
        (html_dir / f'{i:02d}.html').write_text(
            '<!doctype html><meta charset="utf-8"><style>' + B.CSS + '</style>' + page,
            encoding='utf-8',
        )
    structure = {'slides': [
        {'file': f'{i:02d}.png', 'step': step} for i, (_, step) in enumerate(items, 1)
    ]}
    (output / 'structure.json').write_text(
        json.dumps(structure, ensure_ascii=False, indent=2) + '\n', encoding='utf-8',
    )
    (output / 'review-policy.json').write_text(
        '{"required":true,"contrast_required":true,"reason":"Новая сборка: Проверяющий и Критик до показа"}\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    main()
