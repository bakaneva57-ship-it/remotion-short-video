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
"""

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
  'У меня аккаунт имел охват от 5 млн в месяц.',
  ['Но это не давало мне реальных связей.'],
  'IMG_8049'),
 ('Меньше людей',
  'А теперь представь: 3 тысячи подписчиков.',
  ['Пусть даже это будет несколько человек, с кем ты выстраиваешь доверие.'],
  None)]


def pages():
    for step, title, paragraphs, photo in SLIDES:
        visual = screen(POOL / f'{photo}.jpg') if photo else ''
        page = story(visual, escape(title), [escape(p) for p in paragraphs],
                     order='cover' if step == SLIDES[0][0] else 'top')
        if not photo:
            page = page.replace('class="story-page"', 'class="story-page copy-only"', 1)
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
