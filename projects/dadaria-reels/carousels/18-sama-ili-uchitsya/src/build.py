#!/usr/bin/env python3
"""18. Что можно сделать самой, а чему нужно учиться."""
import argparse
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story

POOL = D.parent.parent / 'media/photo-pool'
EXPORT = POOL / 'export-1119/jpg'
PICKS = D.parents[3] / 'knowledge/photo-pick.json'

palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
B.CSS += """
.story-page .visual img{object-fit:cover}
.story-page.cover,.story-page.bottom{padding-top:160px}
"""

# Имена пяти разных файлов из EXPORT после отметок ✓ Даши.
PHOTOS = {}

SLIDES = [
    ('Что можно сделать самой в ИИ, а чему надо учиться?', [
        'Можно самой придумать промпт, загрузить его в Gemini и получить картинку от Nano Banana.',
        'Получится что-то шаблонное, среднее по больнице.',
    ], 'cover', 'Своя картинка'),
    ('С этой картинкой можно зайти в Kling и оживить её.', [
        'Ну и кое-как смонтировать в CapCut. Это будут максимально простые движения.',
    ], 'top', 'Простое движение'),
    ('А если тебе нужно конкретное движение?', [
        'Мы один кадр для заказчика делали очень долго. Искали, как вообще сделать нужную анимацию.',
    ], 'bottom', 'Нужное движение'),
    ('А теперь посмотри на персонажа в соседних кадрах.', [
        'В одном ролике он скачет от кадра к кадру.',
        'В другом он похож сам на себя в каждом кадре. Вот это и есть <em>консистентность</em>.',
    ], 'top', 'Тот же персонаж'),
    ('Нет хука, нет интересного продолжения, и зритель уже в самом начале скучает и перелистывает.', [
        'Когда умеешь расставить кадры по динамике, ты продумываешь каждую секунду.',
        'Разница между роликами не в нейронке, а в голове того, кто делает ролик.',
    ], 'bottom', 'Как автор держит внимание'),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, default=D)
    parser.add_argument('--html-only', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()

    approved = {
        (POOL / path).resolve()
        for path in json.loads(PICKS.read_text(encoding='utf-8'))['picked']
    }
    items = []
    for number, (title, paragraphs, order, step) in enumerate(SLIDES, 1):
        name = PHOTOS.get(number)
        visual = ''
        if name:
            photo = (EXPORT / name).resolve()
            if photo.parent != EXPORT.resolve() or photo not in approved or not photo.is_file():
                parser.error(f'Фото слайда {number} должно быть в export-1119/jpg и иметь ✓ Даши.')
            visual = screen(photo)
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
