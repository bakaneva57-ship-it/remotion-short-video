#!/usr/bin/env python3
"""05: от разговоров о погоде к идее своей игры с Claude Code."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story

palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
B.CSS += """
.story-page .visual.photo img{object-fit:cover;object-position:center 33%}
.story-page .visual.cover-preview {display:grid;place-items:center;background:transparent}
.story-page .visual.cover-preview img{object-fit:contain}
.story-page .visual.prompt-image img{object-position:center 28%}
.story-page .visual.prompt-image figcaption{position:absolute;inset:auto 28px 28px;background:#fff9f4;
 border-radius:16px;padding:25px 30px;font:500 34px/1.3 system-ui}
.story-page .visual.prompt-image small{display:block;font-size:25px;margin-bottom:10px;color:#742646}
.story-page .visual.game{display:grid;place-items:center;background:#e8cbbe}
.game .deck{position:relative;isolation:isolate;box-shadow:14px 18px 0 #e3a8b8;font-size:34px;height:auto;max-height:none;overflow:visible;width:78%;padding:30px 44px;border:2px solid #a75c70;
 border-radius:30px;background:#fffaf0;box-shadow:0 10px 25px #4d21282b;color:#49262c}
.game .deck::before{display:none;content:'';position:absolute;inset:8px -18px -20px 12px;z-index:-1;
 border:2px solid #a75c70;border-radius:30px;background:#fffaf0;transform:rotate(4deg)}
.game .deck small{display:block;font:500 34px/1.2 system-ui;margin-bottom:18px;color:#742646}
.game .deck p{font:400 52px/1.12 Anticva,Georgia,serif}
"""


def photo(name):
    return screen(D / 'src' / f'IMG_{name}.jpg').replace('class="visual"', 'class="visual photo"')


def prompt_example():
    return photo('0157-round3').replace('visual photo', 'visual photo prompt-image').replace(
        '</figure>',
        '<figcaption data-block><small>Пример запроса для Claude Code</small>'
        'Предложи вопросы для первой встречи, чтобы понять, как человек видит семью '
        'и что для него важно в отношениях.</figcaption></figure>',
    )


GAME_CARD = (
    '<figure class="visual game"><div class="deck" data-block>'
    '<small>Пример карточки игры</small><p>Как ты представляешь себе семью?</p></div></figure>'
)


items = [
    (story(photo('8776'), 'Как понять на свидании, <em>твой ли это человек?</em>', [
        'Мне надоело пытаться, и я решила попробовать через Claude Code.',
    ], order='cover'), 'Хук'),
    (story(photo('5354-round3'), 'Я хочу семьи, отношений', [
        'Но мы опять говорим о погоде. И только в конце понимаешь, что у человека совсем другие ценности.',
    ]), 'Точка А'),
    (story(photo('6928-round3'), 'Важное вылетает из головы', [
        'А если достать список вопросов и идти по порядку, как будто устраиваешь интервью. Поэтому я пошла искать игру.',
    ]), 'Почему понадобилась игра'),
    (story(photo('7757-round3'),
           'Я попробовала чужие вопросы', [
        'Но и в интернете, и в карточках попадались вопросы, которые мне на первых встречах вообще не хотелось задавать.',
    ]), 'Два поиска'),
    (story(photo('8099'), 'Блин, у меня мегамозг в ноутбуке', [
        'Почему бы мне не собрать игру самой? Попробую с Claude Code.',
    ]), 'Поворот'),
    (story(prompt_example(),
           'Начну с того, что мне важно', [
        'Объясню задачу и оставлю вопросы, которые сама бы задала.',
    ]), 'Запрос'),
    (story(GAME_CARD,
           'Я бы тоже ответила', [
        'Мне интересно, что каждый из нас имеет в виду.',
    ]), 'Один вопрос'),
    (story(photo('1115-round3'), 'Первую версию я хочу сделать для себя', [
        'Игра пока на стадии идеи. Хочу начать с тех разговоров, которых мне самой не хватает.',
    ]), 'Первая версия'),
    (story(photo('6295-round3'),
           'Что ты давно ищешь для себя?', [
        'Опиши Claude Code одну вещь, которой тебе не хватает, и что с ней должно получаться. Если пригодится тебе, можно дать попробовать другим.',
    ]), 'Первый шаг'),
    (story(screen(D / 'src/studio-03-cover-round3.jpg').replace('class="visual"', 'class="visual cover-preview"'),
           'Я сейчас учусь вайб-кодингу', [
        'Про монтажную Студию, которую я уже собрала, рассказала в карусели № 03.',
        'Присоединяйся, если тебе тоже интересно, как это монетизировать.',
    ]), 'Призыв'),
]


def main():
    output = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D
    build(output, items, __doc__)


if __name__ == '__main__':
    main()
