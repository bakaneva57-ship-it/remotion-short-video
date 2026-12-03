#!/usr/bin/env python3
"""Карусель 09. Каркас 10 и сборка HTML без Chrome."""
import argparse
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))

from approved_layout import palette, screen
from story_layout import build_story10

palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
POOL = D.parent.parent / 'media/photo-pool'

SLIDES = [
    # 01 — хук
    ('Заказ завис в Shein, а я не хочу разбираться ни в каком языке', [
    ], 'cover', '@looks-1119/wide-leg.jpg'),
    # 02 — проблема
    ('Нужно писать в поддержку', [
        'Только они на вьетнамском и английском. И так с каждым сообщением — туда-обратно.',
    ], 'top', '%photo-pool/shein/app.png'),
    # 03 — мысль
    ('А если за меня будет писать Клод?', [
        'Я объяснила по-русски что случилось. Он зашёл в их чат и написал сам.',
    ], 'bottom', '@looks-1119/black-sport.jpg'),
    # 04 — как работало
    ('Пока Клод общался с поддержкой', [
        'Я занималась своим. Только спрашивала: «ну что там?»',
    ], 'top', '@looks-1119/burgundy.jpg'),
    # 05 — пересказ по-русски
    ('Он пересказывал мне по-русски', [
        'Что сказала поддержка, что им нужно, что он им ответил.',
    ], 'top', 'gallery-1119/IMG_2487.jpg'),
    # 06 — диалог
    ('Я ни разу не открыла переводчик', [
        'Только спрашивала Клода: «что происходит?» Он докладывал.',
    ], 'bottom', 'gallery-1119/IMG_3757.jpg'),
    # 07 — итог
    ('Чем закончилось?', [
        'Ничем особенным. Просто переоформила заказ. Он сам всё оформил.',
    ], 'top', 'gallery-1119/IMG_0703.jpg'),
    # 08 — интересный факт
    ('Но вот что важно', [
        'Это работает. Не нужно знать язык.',
        'Любой сервис. Любая поддержка. Если объяснила по-русски — Клод справился сам.',
    ], 'bottom', '@looks-1119/pink.jpg'),
    # 09 — зачем это знать
    ('Это можно внедрить', [
        'Если ты часто сталкиваешься с иностранными сервисами и не хочешь разбираться —',
        'это работает прямо сейчас.',
    ], 'top', '@looks-1119/denim-full.jpg'),
    # 10 — CTA
    ('Хочешь посмотреть, как я работаю с Claude?', [
        'Напиши <em>«СТУДИЯ»</em> в директ.',
    ], 'cover', '@looks-1119/brown.jpg'),
]


def visual_for(asset):
    if asset.startswith('%'):
        return screen((POOL.parent / asset[1:]).resolve(strict=True))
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
