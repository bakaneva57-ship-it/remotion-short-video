#!/usr/bin/env python3
"""14. Почему бесит ИИ-стиль без причины."""
import argparse
import json
from pathlib import Path
import sys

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
    (story(photo('IMG_1766.jpg', 'center 26%'),
           'Меня бесит, когда <em>стиль выбирают без причины.</em>', [
               'Показывают концепты, в которых нет смысла и непонятно, для кого они.',
           ], order='cover'), 'Стиль без причины'),
    (story(photo('IMG_2535.jpg', 'center 47%'),
           '«Вот десять работ моих учеников, смотрите, как классно!»', [
               'Читала пост одного креатора, у которого есть ученики.',
               'И у меня один глобальный вопрос: в чём смысл?',
           ]), 'Пост с работами учеников'),
    (story(photo('IMG_1540.jpg', 'center 45%'),
           'Каждая <em>деталь</em> имеет значение.', [
               'Когда ты отдаёшь нейронке решать важные элементы, авторской задумки нет.',
           ], order='bottom'), 'Решения автора'),
    (story(photo('IMG_2537.jpg', 'center 53%'),
           'Чтобы это <em>откликалось в сердце зрителя.</em>', [
               'Даже если это вообще на бумаге нарисовано.',
           ]), 'Что получает зритель'),
    (story(photo('IMG_8397.jpg', 'center 57%'),
           'Ты сделал работу. <em>Можешь объяснить?</em>', [
               'О чём она? Для кого она? Почему ты выбрал то или иное решение?',
           ], order='bottom'), 'Три вопроса к работе'),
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
