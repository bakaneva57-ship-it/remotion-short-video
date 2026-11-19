#!/usr/bin/env python3
"""05: от разговоров о погоде к идее своей игры с Claude Code."""
import argparse
from html import escape
import json
import shutil
import sys
import time
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story

palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
B.CSS += """
.story-page .visual{flex:1 1 0;min-height:0;overflow:hidden}
.story-page .visual.photo img{object-fit:cover}
.story-page .visual.studio-preview{background:transparent}
.story-page .visual.studio-preview img{object-fit:contain}
.topic-cards{display:flex;flex-direction:column;justify-content:center;gap:28px;padding:72px;background:#f5e3e5;border-radius:28px;color:#49262c}
.different-values{display:flex;align-items:center;justify-content:center;gap:34px;background:#f5e3e5;border-radius:28px}
.different-values span{position:relative;width:32%;height:24%;border:4px solid #9a365e;border-radius:28px;background:#fff9f4}
.different-values span:first-child{align-self:center;transform:translateY(-32%)}
.different-values span:last-child{transform:translateY(32%);background:#ffc2d9}
.topic-cards small{font-size:34px}
.topic-cards strong{font-size:52px;padding:30px;background:#fff9f4;border-radius:18px}
.story-page .quote p span{background:#fff9f4;color:#49262c;padding:6px 14px;border-radius:12px;
 -webkit-box-decoration-break:clone;box-decoration-break:clone}
"""

POOL = D.parent.parent / 'media/photo-pool'
STUDIO = POOL / 'studio-screens/05-studio-card-full.png'


def photo(name, position='center 33%'):
    return screen(D / 'src' / name).replace('class="visual"', 'class="visual photo"').replace(
        '<img ', f'<img style="object-position:{position}" ', 1,
    )


def question_cards(first, second, *, label):
    return (f'<figure class="visual topic-cards"><small>{escape(label)}</small>'
            f'<strong>{escape(first)}</strong><strong>{escape(second)}</strong></figure>')


items = [
    (story(photo('IMG_8776.jpg'), 'Как понять на свидании, <em>твой ли это человек?</em>', [
        'Мне надоело пытаться, и я нашла выход через Claude Code. Кстати, я вообще не программист.',
    ], order='cover'), 'Хук'),
    (story(photo('IMG_5354-round3.jpg'), 'Я хочу семью, отношения.', [
        'Но каждый раз хожу на свидания, и мы общаемся об одном и том же. А мне неинтересно о погоде.',
    ]), 'Точка А'),
    (story('<figure class="visual different-values" aria-hidden="true"><span></span><span></span></figure>', 'И в конце ты понимаешь, что у человека абсолютно другие ценности.', [
        'Значит, имеет смысл начинать с вопросов.',
    ]), 'Разные ценности'),
    (story(question_cards('О погоде', 'О ценностях', label='Темы разговора'), 'Важные вопросы теряются.', [
        'Что-то важное ты забываешь в моменте. И не хочется устраивать как будто интервью. Поэтому круто, когда есть игра.',
    ]), 'Зачем игра'),
    (story(photo('IMG_8099.jpg'), 'И я пыталась найти игру.', [
        'С первого раза не получилось.',
    ]), 'Первая попытка'),
    (story(question_cards('Claude Code', 'Идея игры', label='Схема работы'), 'И я подумала:', [
        '«Блин, у меня мегамозг в ноутбуке. Почему бы я не собрала это сама?»',
    ]).replace('class="tb"', 'class="tb quote"', 1), 'Поворот'),
    (story(question_cards('Вопросы для пары', 'С чего начать разговор?', label='Макет карточки'), 'И вот так рождается MVP.', [
        'Мне этого не хватает, я его соберу. Хотите его получить?',
    ]), 'Первая версия'),
    (story(screen(STUDIO).replace('class="visual"', 'class="visual studio-preview"'), 'Понять, что у вас такая боль.', [
        'Сделать для себя, потом продать другим. И вы так можете делать с любым продуктом.',
    ]), 'От своей боли к продукту'),
    (story('', 'Я сейчас учусь вайб-кодингу.', [
        'Я монтажную Студию создала, про неё в карусели № 03.',
    ]), 'Отсылка к Студии'),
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
    stale = html_dir / '10.html'
    if stale.exists():
        archive = output / f'old-tail-{time.time_ns()}' / 'html'
        archive.mkdir(parents=True)
        shutil.move(stale, archive / stale.name)
    (output / 'structure.json').write_text(
        json.dumps({'slides': structure}, ensure_ascii=False, indent=1) + '\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    main()
