#!/usr/bin/env python3
"""16. Как добавить ИИ к навыкам, которые уже есть."""
import argparse
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story

POOL = D.parent.parent / 'media/photo-pool/export-1119/jpg'
palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
B.CSS += """
.story-page .visual img{object-fit:cover}
.story-page.cover,.story-page.bottom{padding-top:160px}
"""

# Заполнить именами файлов из export-1119/jpg после отметок ✓ Даши.
PHOTOS = {}

SLIDES = [
    ('Меня бесят эти приукрашивания, когда говорят: «Вот, вы научитесь ИИшкам».', [
        'Может быть, большинству людей нужно тупо знать, что ИИ вообще есть.',
        'У них даже времени нет разбираться суперглубоко.',
    ], 'cover', 'Обещания'),
    ('У меня на курсе часто так и было: у человека не было времени его пройти.', [
        'Он просто хотел быть на волне, чтобы ему базово объяснили, <em>что происходит на рынке</em>. Не всем же нужно на этом зарабатывать.',
    ], 'bottom', 'Зачем приходили на курс'),
    ('Можно просто получить навык и понять, как его интегрировать в свою жизнь.', [
        'Зачем тебе полностью всё менять? Как с твоими уже <em>ключевыми навыками</em> вот это всё использовать?',
    ], 'top', 'Свои ключевые навыки'),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, default=D)
    parser.add_argument('--html-only', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()

    items = []
    for number, (title, paragraphs, order, step) in enumerate(SLIDES, 1):
        photo = PHOTOS.get(number)
        visual = screen(POOL / photo) if photo else ''
        items.append((story(visual, title, paragraphs, order=order), step))

    if not args.html_only:
        if any(not PHOTOS.get(number) for number in range(1, len(SLIDES) + 1)):
            parser.error('Нужно больше ✓ фото. См. PASSPORT.md.')
        build(output, items, __doc__)
        return

    html_dir = output / 'html'
    html_dir.mkdir(parents=True, exist_ok=True)
    structure = []
    for number, (page, step) in enumerate(items, 1):
        (html_dir / f'{number:02d}.html').write_text(
            '<!doctype html><meta charset="utf-8"><style>' + B.CSS + '</style>' + page,
            encoding='utf-8',
        )
        structure.append({'file': f'{number:02d}.png', 'step': step})
    (output / 'structure.json').write_text(
        json.dumps({'slides': structure}, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    main()
