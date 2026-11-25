#!/usr/bin/env python3
"""17. Сменила деятельность, уехала и начала с нуля."""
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
    ('У меня осталось денег на <em>месяц жизни</em>.', [
        'Я выгорела с прошлой работы, у меня было расставание.',
        'Я улетела на Бали начинать всё с нуля и занялась ИИшкой.',
    ], 'cover', 'Запас на месяц'),
    ('Я ничего не умела делать в ИИ.', [
        'Первые две-три недели училась делать сэмплы, пробовала разные стили и воплощала свои безумные идеи.',
        'Так у меня появились первые работы, и я стала понимать, насколько это всё сложно.',
    ], 'top', 'Первые работы'),
    ('И я сразу же начала писать о своих успехах.', [
        'Писала в Телеграме, вела Threads и в Инстаграме немножко об этом болтала.',
        'Так у моего канала появились подписчики, а сам он резко ушёл в сторону ИИшки.',
    ], 'bottom', 'Блог'),
    ('Первое время я была уверена, что всё-таки умру.', [
        'У меня никто ничего не заказывал. Я делала примеры для брендов, а они их тупо игнорировали.',
    ], 'top', 'Тишина от брендов'),
    ('На 14-й день челленджа я сделала <em>первый платный заказ</em> на нейрофотосессию.', [
        'Удалось примерить четыре образа.',
        'Поняла, что нужно повышать чек, потому что в ИИ я могу бесконечно сидеть, улучшать и экспериментировать.',
    ], 'bottom', 'Первый платный заказ'),
    ('На руках у меня со всего этого было <em>30 000 за месяц</em>.', [
        'О том, как проходил каждый день челленджа, я писала в своём Телеграме.',
    ], 'top', 'Первый месяц'),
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
