#!/usr/bin/env python3
"""05: от разговоров о погоде к идее своей игры с Claude Code."""
import argparse
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story

palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
B.CSS += """
.story-page.cover{padding-top:160px;padding-bottom:80px}
.story-page .visual img{object-fit:contain}
"""

ASSETS = {
    1: D / 'src' / 'IMG_8776.jpg',
    12: D / 'src' / 'studio-03-cover-round3.jpg',
}

SLIDES = [
    ('Хук', 'Как понять на свидании, <em>твой ли это человек?</em>', [
        'Мне надоело пытаться. Я нашла выход через Claude Code.',
    ]),
    ('Где я была', 'Я хочу семью, отношения.', [
        'Но каждый раз хожу на свидания — и мы общаемся об одном и том же. Мне неинтересно о погоде.',
    ]),
    ('Боль', 'И только в конце понимаешь: у него абсолютно другие ценности.', [
        'Соответственно, имеет смысл начинать с вопросов.',
    ]),
    ('Зачем игра', 'Но важные вопросы — типа, что-то теряется в моменте.', [
        'Вспомнить не можешь, а устраивать интервью не хочется. Поэтому и нужна игра.',
    ]),
    ('Что я пробовала', 'Начала искать игры на сайтах.', [
        'Попадались какие-то стрёмные вопросы. «Сколько тебе раз в неделю нормально?» Я вообще не хочу с этого начинать.',
    ]),
    ('Что не подошло', 'Прислали карточки на рекламу. Я не могла заранее посмотреть, какие вопросы.', [
        'А мне было важно совсем другое: понять, совпадают ли ценности.',
    ]),
    ('Поворот', 'Блин, у меня мегамозг в ноутбуке.', [
        'Почему бы не собрать такую игру самой?',
    ]),
    ('MVP', 'Мне этого не хватает — значит, я это соберу.', [
        'И вот так рождается MVP. Сначала для себя, потом отдаёшь другим.',
    ]),
    ('Как работает', 'Я описала Клоду, что мне нужно.', [
        'Вопросы, которые выявляют ценности. Не светская болтовня, а то, что реально важно.',
        'Он помог структурировать игру.',
    ]),
    ('Пример', 'Вопрос из игры: «Кто принимает финансовые решения в отношениях?»', [
        'И сразу видно, у кого какие установки.',
        'Не интервью. Игра. Расслабляет.',
    ]),
    ('Вывод', 'И ты так можешь делать с любым продуктом.', [
        'Чувствуешь, чего тебе не хватает — делаешь для себя.',
        'А потом отдаёшь другим. Вот такой мир.',
    ]),
    ('Мой пример', 'Вот я монтажную Студию создала.', [
        'Тоже началось с личной боли — не могла нормально монтировать.',
        'Теперь это работает и для других.',
    ]),
    ('Призыв', 'Я рассказываю, как учусь вайб-кодингу и что у меня получается.', [
        'Присоединяйся, смотри.',
    ]),
]


def pages():
    for number, (step, title, paragraphs) in enumerate(SLIDES, 1):
        asset = ASSETS.get(number)
        visual = screen(asset.resolve(strict=True)) if asset else None
        yield story(visual, title, paragraphs, order='cover' if number == 1 else 'top'), step


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, default=D)
    parser.add_argument('--html-only', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    items = list(pages())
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
        entry = {'file': f'{i:02d}.png', 'step': step}
        if i in ASSETS:
            entry['photo'] = ASSETS[i].name
        else:
            entry['layout'] = 'type'
        structure.append(entry)
    (output / 'structure.json').write_text(
        json.dumps({'slides': structure}, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    main()
