#!/usr/bin/env python3
"""Карусель 17. Каркас 10 и сборка HTML без Chrome."""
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
    ('У меня осталось денег на <em>месяц жизни</em>', [
    ], 'cover', None),
    ('Я улетела на Бали', [
        'Я выгорела с прошлой работы. У меня было расставание.',
    ], 'top', None),
    ('В ИИ я ничего не умела', [
        'Поэтому мне пришлось учиться.',
    ], 'bottom', '../selfies-1118/jpg/IMG_9430.jpg'),
    ('Бренды игнорировали мои примеры', [
        'Поначалу заказов не было. Я была уверена, что умру.',
    ], 'top', '../selfies-1118/jpg/IMG_9622.jpg'),
    ('Я сразу начала писать о своих успехах', [
        'Вела Threads, в Инстаграме немножко об этом болтала.',
    ], 'top', None),
    ('Первые две-три недели', [
        'Училась делать сэмплы. Так появились первые работы.',
    ], 'top', None),
    ('Первый платный заказ на 14-й день', [
        'Сделала нейрофотосессию. Удалось примерить четыре образа.',
    ], 'top', None),
    ('30 000 за первый месяц', [
        'Я стала писать про ИИ в Telegram. Так пришли подписчики.',
    ], 'top', None),
    ('Поняла, что надо повышать чек', [
        'В ИИ я могу бесконечно сидеть, улучшать и экспериментировать.',
    ], 'top', None),
    ('Как проходил каждый день челленджа', [
        'Об этом я писала в своём <em>Телеграме</em>.',
    ], 'cover', '../selfies-1118/jpg/IMG_9624.jpg'),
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
