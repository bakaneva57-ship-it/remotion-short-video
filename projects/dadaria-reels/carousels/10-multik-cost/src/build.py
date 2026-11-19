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
.story-page.hero-cover {background:#fff;padding-top:164px;gap:14px}
.story-page.hero-cover .tb h2 {font-size:86px}
.story-page.hero-cover .visual {background:#fff;border-radius:0}
.story-page.hero-cover .visual img {object-fit:contain;object-position:center bottom}
.story-page .visual.track-photo {background:transparent}
.story-page .visual.track-photo img {object-fit:cover;object-position:center 35%}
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


items = [
    (story(frame('hero-cover-round2'), 'Как я сделала мульт <em>без рисования</em>',
           ['Собрала снипет под свой трек с нейронками и кодом.'])
     .replace('class="story-page"', 'class="story-page hero-cover"', 1), 'Хук'),
    (story(frame('IMG_2815').replace('class="visual"', 'class="visual track-photo"'),
           'Взяла 10 секунд своей <em>«Демагогии»</em>',
           ['Мой трек уже на площадках. Для снипета выбрала кусок, который начинается с «Too slow!».']), 'Трек'),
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
    (story(frame('sound'), 'На каждую фразу своё действие',
           ['Я разбила отрывок по фразам. Пою про скорость, и начинается погоня. Дохожу до ускорителей, и у тачки появляется реактивная тяга. Слова тоже появляются под трек.'],
           order='bottom'), 'Слова и визуал'),
    # Для показа вместо 07.png используется png/video-slide.mp4 со звуком.
    (story(frame('story'), 'Вот что у меня получилось',
           ['Включи звук. Это 10 секунд «Демагогии».']), 'Результат: видео со звуком'),
    (story(frame('cta-round2'), 'Попробуй с одной фразы своего трека',
           ['Придумай, что произойдёт в кадре под эти слова.',
            'Хочешь посмотреть, как я собираю такие снипеты кодом? Напиши <em>«СТУДИЯ»</em> в директ.']), 'Первый шаг и призыв'),
]
