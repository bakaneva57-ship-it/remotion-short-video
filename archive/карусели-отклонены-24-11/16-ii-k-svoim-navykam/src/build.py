#!/usr/bin/env python3
"""Карусель 16. Каркас 10 и сборка HTML без Chrome."""
import argparse
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from story_layout import build_story10

palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
B.CSS += """
.story-page:not(.cover):not(.type){padding-top:170px;padding-bottom:84px}
.story-page.bottom:not(.type){padding-top:170px}
"""
POOL = D.parent.parent / 'media/photo-pool'

SLIDES = [
    ('«Вот, вы научитесь ИИшкам»', [
    ], 'cover', 'gallery-1119/IMG_4417.jpg'),
    ('У меня на курсе', [
        'У меня часто кто-то не проходил курс. Человек просто хотел быть на волне.',
    ], 'top', 'gallery-1119/IMG_6772.jpg'),
    ('У людей даже времени нет', [
        'Разбираться суперглубоко.',
    ], 'bottom', None),
    ('И тут обещают, что вы всему научитесь', [
        'Меня бесят какие-то нереалистичные приукрашивания.',
    ], 'top', None),
    ('Зачем тебе полностью всё менять?', [
        'Можно просто получить навык.',
    ], 'top', None),
    ('Начать можно с того, что уже умеешь', [
        'Как с твоими уже ключевыми навыками это всё использовать?',
    ], 'bottom', None),
    ('Я вижу это по тому, зачем шли на курс', [
        'Хотели, чтобы им базово объяснили, что происходит на рынке.',
    ], 'top', None),
    ('Понять, как это встроить в жизнь', [
        'Как интегрировать навык в свою жизнь.',
    ], 'bottom', None),
    ('Не всем нужно на этом зарабатывать', [
        'Может быть, большинству людей нужно тупо знать, что ИИ вообще есть.',
    ], 'top', None),
    ('Как ты можешь использовать ИИ в своей работе?', [
    ], 'cover', None),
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
