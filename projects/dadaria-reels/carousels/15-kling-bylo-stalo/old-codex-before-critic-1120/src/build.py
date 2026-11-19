#!/usr/bin/env python3
"""15. Полгода от раскадровок в Kling 2.5 до Seedance."""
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
.story-page.cover{padding-top:160px}
"""


def photo(name, position):
    return screen(POOL / name).replace(
        '<img ', f'<img style="object-position:{position}" ', 1,
    )


items = [
    (story(photo('IMG_8100.jpg', 'center 45%'),
           'Я не верила, что <em>ИИ-видео</em> станет так повсеместно.', [],
           order='cover'), 'Ожидания'),
    (story(photo('IMG_9618.jpg', 'center 55%'),
           'Когда я начинала, мы делали раскадровки в <em>Kling 2.5</em>.', [
               'Вообще страдали.',
           ]), 'Раскадровки'),
    (story(photo('IMG_9824.jpg', 'center 58%'),
           'Потом появился <em>Seedance</em>.', [],
           order='bottom'), 'Появление Seedance'),
    (story(photo('IMG_8717.jpg', 'center 55%'),
           'Прошло буквально <em>полгода.</em> И всё изменилось.', [
               'В Азии вокруг меня очень много маркетологов занимаются этим.',
           ]), 'Полгода спустя'),
    (story(photo('IMG_6296.jpg', 'center 42%'),
           'Столько всего стало <em>доступно.</em>', [
               'Тут новое окно для тех, кто хочет осваивать новые технологии.',
           ], order='bottom'), 'Что открылось'),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, default=D)
    parser.add_argument('--html-only', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    if not args.html_only:
        build(output, items, __doc__)
        return

    html_dir = output / 'html'
    html_dir.mkdir(parents=True, exist_ok=True)
    structure = []
    for i, (page, step) in enumerate(items, 1):
        (html_dir / f'{i:02d}.html').write_text(
            '<!doctype html><meta charset="utf-8"><style>' + B.CSS + '</style>' + page,
            encoding='utf-8',
        )
        structure.append({'file': f'{i:02d}.png', 'step': step})
    (output / 'structure.json').write_text(
        json.dumps({'slides': structure}, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    main()
