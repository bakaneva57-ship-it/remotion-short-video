#!/usr/bin/env python3
"""Карусель 18. Каркас 10 и сборка HTML без Chrome."""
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
    ('Что в ИИ можно сделать самой?', [
    ], 'cover', '../selfies-1118/jpg/IMG_9625.jpg'),
    ('Можно самой придумать промпт', [
        'Загрузить его в Gemini и получить картинку от Nano Banana.',
    ], 'top', '../selfies-1118/jpg/IMG_9703.jpg'),
    ('Получится что-то среднее по больнице', [
        'Что-то шаблонное.',
    ], 'bottom', '../selfies-1118/jpg/IMG_9704.jpg'),
    ('Пробую простую анимацию', [
        'Зайти в Kling и кое-как смонтировать в CapCut.',
    ], 'top', None),
    ('А если нужно конкретное движение?', [
        'Сложным анимациям нужно учиться.',
    ], 'top', None),
    ('Один кадр для заказчика', [
        'Долго искали, как сделать нужную анимацию.',
    ], 'top', None),
    ('Персонаж похож сам на себя?', [
        'В одном ролике консистентность скачет от кадра к кадру. В другом персонаж похож сам на себя в каждом кадре.',
    ], 'top', None),
    ('Зритель скучает уже в начале', [
        'Нет хука, и он перелистывает.',
    ], 'top', None),
    ('Ты продумываешь каждую секунду', [
        'Когда умеешь грамотно расставлять кадры по динамике. Разница между роликами в голове того, кто их делает.',
    ], 'top', None),
    ('Посмотри на персонажа в соседних кадрах', [
        'Он похож сам на себя?',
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
