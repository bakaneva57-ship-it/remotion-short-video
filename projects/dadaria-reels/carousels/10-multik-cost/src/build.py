#!/usr/bin/env python3
"""Как я собрала мультяшный снипет под «Демагогию»."""

import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))
from heardlib import B, build
from approved_layout import palette, screen
from story_layout import story

palette('#fff8ee', '#f3e9e3', '#9c3054', '#ffd3e6')

B.CSS += """
.story-page.text-only { justify-content: center }
.story-page.text-only h2 { font-size: 76px }
.story-page .visual.frame-pair {
 display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px
}
.story-page .visual.frame-pair img { min-height: 0 }
"""


def frame(name):
    return screen(D / 'src' / f'{name}.jpg')


def frame_pair(first, second):
    images = ''.join(
        f'<img src="{(D / "src" / f"{name}.jpg").as_uri()}" alt="{description}">'
        for name, description in (first, second)
    )
    return f'<figure class="visual frame-pair">{images}</figure>'


def text_slide(title, paragraphs):
    return story('', title, paragraphs).replace('class="story-page"', 'class="story-page text-only"', 1)


items = [
    (story(frame('cover'), 'Я сделала себе мультик <em>с нейронками</em>',
           ['Я сама его вообще не рисовала. Сколько будет стоить такой снипет, если научиться делать его самой?'],
           order='cover'), 'Хук'),
    (text_slide('У меня есть трек <em>«Демагогия»</em>',
                ['Я артистка, и мой трек уже есть на всех площадках. Для снипета я взяла отрывок, который начинается с «Too slow!».']),
     'Трек'),
    (story(frame('reel-reference'), 'В Reels увидела мультик под песню',
           ['Он набирал много просмотров. Вот кадр из того Reels от @4kcarpet.',
            'Я подумала: «А круто было бы перенести это на мой трек».']), 'Поворот и исходник'),
    (story(frame('reel-style'), 'Что за <em>стилёк</em>?',
           ['Я сама не знала, пока не скинула пример нейронке. Разобрали, из чего складывается стиль Flipnote: дрожащие линии, штриховка точками и слова, которые будто написали от руки.'],
           order='bottom'), 'Разбор стиля'),
    (story(frame_pair(('hero', 'Героиня в розовой машине во время погони'),
                      ('end', 'Та же героиня в очках рядом с машиной')),
           'Героиню должно быть легко узнать',
           ['Оставила ей чёлку, очки и розовую тачку. Даже когда план меняется, видно, что это всё ещё она.']), 'Героиня'),
    (story(frame('sound'), 'На каждую фразу — своё действие',
           ['Я разбила отрывок по фразам. Пою про скорость — начинается погоня. Дохожу до ускорителей — у тачки появляется реактивная тяга. Слова тоже появляются под трек.'],
           order='bottom'), 'Слова и визуал'),
    (text_slide('Сколько это стоит?',
                ['За эту пробу у меня нет точной суммы. Движение в ней собрали кодом.',
                 'Если хочешь попробовать, возьми 10 секунд своего трека. Выбери одну фразу и придумай, что произойдёт в кадре под эти слова.']), 'Цена и первый шаг'),
    # При сборке карусели для показа вместо 08.png идёт png/video-slide.mp4.
    (story(frame('story'), 'Вот что у меня получилось',
           ['Включи звук. Это 10 секунд «Демагогии».']), 'Результат: видео со звуком'),
    (text_slide('Хочешь так же под <em>свой трек</em>?',
                ['Напиши <em>«СТУДИЯ»</em> в директ. Покажу, как я собираю такие снипеты кодом, или соберу тебе серию в нужном стиле.']), 'Призыв'),
]
