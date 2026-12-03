#!/usr/bin/env python3
"""Карусель 15. Каркас 10 и сборка HTML без Chrome."""
import argparse
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import palette, screen
from story_layout import build_story10

palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
POOL = D.parent.parent / 'media/photo-pool'

SLIDES = [
    ('Полгода. И всё изменилось', [
    ], 'cover', 'export-1119/jpg/IMG_8100.jpg'),
    ('Когда я начинала', [
        'Мы делали раскадровки в Kling 2.5.',
    ], 'top', 'gallery-1119/IMG_0294.jpg'),
    ('Вообще страдали', [
        'Я тогда не верила, что технология так быстро разовьётся.',
    ], 'bottom', None),
    ('Раскадровки собирали руками', [
        'Тогда работали в Kling 2.5.',
    ], 'top', None),
    ('Потом появился Seedance', [
        'Я не думала, что он станет таким дешёвым. Что это будет доступно всем, кто хочет.',
    ], 'top', None),
    ('Мне дали безлим на Higgsfield', [
        'Я неделю по 13 часов там сижу. Делаю две работы, которыми горжусь.',
    ], 'bottom', 'gallery-1119/IMG_1424.jpg'),
    ('Две работы по семь минут', [
        'И экономлю 1500 долларов на безлиме. Тогда всё стало проще, понятнее и дешевле, чем полгода назад.',
    ], 'top', None),
    ('Что я заметила в Азии', [
        'Вокруг меня много маркетологов, которые этим занимаются.',
    ], 'top', None),
    ('Тут новое окно', [
        'Для тех, кто хочет осваивать новые технологии. Столько всего стало доступно.',
    ], 'top', 'gallery-1119/original 2023-11-03 182621.883.jpg'),
    ('А у вас как идёт?', [
    ], 'cover', 'gallery-1119/IMG_3013.jpg'),
]


def visual_for(asset):
    if asset is None:
        return None
    path = D / 'src' / asset[1:] if asset.startswith('@') else POOL / asset
    return screen(path.resolve(strict=True)).replace('class="visual"', 'class="visual photo"', 1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, default=D)
    parser.add_argument('--html-only', action='store_true')
    args = parser.parse_args()
    rows = [(title, paragraphs, order, visual_for(asset))
            for title, paragraphs, order, asset in SLIDES]
    build_story10(args.output.resolve(), rows, html_only=args.html_only)
