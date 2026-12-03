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

palette('#fff7f3', '#eee1de', '#923d60', '#ffc2d9')
B.CSS += """
.story-page .visual img{object-fit:cover;object-position:center 38%}
.story-page .photo-slot{display:grid;place-items:center;font-size:34px;color:#49262c}
"""

PHOTO_SLOT = '<figure class="visual photo-slot" data-photo-status="нужно ✓">нужно ✓</figure>'
PHOTOS = {}

SLIDES = [
    # 01 — хук
    ('Хук', '100 тысяч на фигуру или 3 тысячи на тебя?', [
        'Представь, что у тебя 100 тысяч подписчиков. Они пришли на один тип контента.',
        'Захочешь поменять — уйдут.',
    ]),
    # 02 — история знакомой
    ('Пример', 'У меня была знакомая со 100 тысячами подписчиков.', [
        'Красивые фотки, но сексуализированные. Она рассказывала: на другой контент не приходят.',
        'Цифра большая. Аудитория — не её.',
    ]),
    # 03 — мёртвые подписчики
    ('Ловушка', 'У тебя цифра висит, и ты считаешь себя крутым.', [
        'Но если тебя ценят за внешность, а не за то, что ты думаешь и говоришь —',
        'в нужный момент эта цифра не сыграет.',
    ]),
    # 04 — личный кейс: 5 млн охват
    ('Мой опыт', 'У меня самой был охват от 5 млн в месяц.', [
        'И это не давало мне реальных связей. Просто большая цифра.',
    ]),
    # 05 — но потом
    ('Поворот', 'Потом у меня был аккаунт с 10 тысячами просмотров.', [
        'И меня купили на холодную. Просто потому что люди читали и доверяли.',
    ]),
    # 06 — лайфхак
    ('Лайфхак', 'Вот что я поняла:', [
        'Если люди тебя считывают и доверяют тебе — это главное.',
        'Неважно, сколько подписчиков. Важно, верят ли они тебе.',
    ]),
    # 07 — поворот к малой аудитории
    ('Маленькая аудитория', 'Три тысячи подписчиков, которые тебе верят,', [
        'лучше, чем сто тысяч, которые пришли на жопу.',
    ]),
    # 08 — стеснение
    ('Это про тебя?', 'Мы все переживаем, что нас смотрят 50 человек.', [
        'Или сто, или пятьсот. Из-за этого люди вообще не ведут блог.',
        'Но 50 человек, которые тебе доверяют — это уже что-то.',
    ]),
    # 09 — один человек
    ('Один человек', 'Если ты изменишь жизнь хотя бы одного человека —', [
        'это лучше, чем сто тысяч, которые просто скроллят мимо.',
    ]),
    # 10 — CTA
    ('Призыв', 'Подписывайся.', [
        'Я рассказываю, как строить аудиторию, которая тебе верит, и что я делаю.',
    ]),
]


def pages():
    for number, (step, title, paragraphs) in enumerate(SLIDES, 1):
        photo = PHOTOS.get(number)
        visual = screen(D / 'src' / photo) if photo else PHOTO_SLOT
        yield story(visual, escape(title), [escape(p) for p in paragraphs],
                    order='cover' if number == 1 else 'top'), step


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
        {'file': f'{i:02d}.png', 'step': step, 'photo': PHOTOS.get(i, 'нужно ✓')} for i, (_, step) in enumerate(items, 1)
    ]}
    (output / 'structure.json').write_text(
        json.dumps(structure, ensure_ascii=False, indent=2) + '\n', encoding='utf-8',
    )


if __name__ == '__main__':
    main()
