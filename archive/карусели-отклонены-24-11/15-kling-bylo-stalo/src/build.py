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
           'Когда я начинала делать <em>ИИ-видео</em>, мы делали раскадровки в Kling 2.5.', [
               'Вообще страдали. Я тогда не верила, что всё так быстро разовьётся.',
           ], order='cover'), 'Раскадровки в Kling 2.5'),
    (story(photo('IMG_9618.jpg', 'center 55%'),
           'Потом появился <em>Seedance</em>.', [
               'Я не думала, что он станет таким дешёвым.',
               'Что он будет доступен всем, кто хочет.',
           ], order='top'), 'Появился Seedance'),
    (story(photo('IMG_9824.jpg', 'center 58%'),
           'И я не думала, что так быстро начнут решаться проблемы, с которыми мы возились.', [
               'Прошло буквально <em>полгода</em>. И всё изменилось.',
           ], order='bottom'), 'Полгода спустя'),
    (story(photo('IMG_8717.jpg', 'center 55%'),
           'У меня в Азии вокруг очень много маркетологов, которые уже делают ИИ-видео.', [
               'Не знаю, насколько это повсеместно в мире, но я вокруг себя вижу этого очень много.',
           ], order='top'), 'Что заметила в Азии'),
    (story(photo('IMG_6296.jpg', 'center 42%'),
           'Тут новое окно для тех, кто хочет осваивать <em>новые технологии</em>.', [
               'Столько всего стало доступно. А у вас как идёт?',
           ], order='bottom'), 'Вопрос читателю'),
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
