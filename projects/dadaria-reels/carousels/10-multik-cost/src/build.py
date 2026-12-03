#!/usr/bin/env python3
"""Как я собрала мультяшный снипет под «Демагогию»."""

import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))
from heardlib import B, M
from approved_layout import palette, screen
from story_layout import build_story10

palette('#fff8ee', '#f3e9e3', '#9c3054', '#ffd3e6')

B.CSS += """
.story-page:not(:has(.visual)){justify-content:center;padding-bottom:180px}
.story-page.cover {background:#fff;padding-top:164px;gap:14px}
.story-page.cover .tb h2 {font-size:86px}
.story-page.cover .visual {background:#fff;border-radius:0}
.story-page.cover .visual img {object-fit:contain;object-position:center bottom}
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


slides = [
    ('Я решила сделать себе снипет с помощью нейронок',
     ['И сама его вообще не рисовала.'], 'cover', frame('hero-cover-round2')),
    ('Я артистка, у меня есть трек',
     ['Песня называется «Демагогия». Она есть на площадках.'], 'bottom',
     screen(M / 'photo-pool/gallery-1119/IMG_0285.jpg').replace('class="visual"', 'class="visual photo"')),
    ('«Too slow!»', ['Это начало отрывка. Я увидела в Reels необычный мультик под песню, он набирал много просмотров.'], 'top', ''),
    ('Я не знала, что это за стиль',
     ['Скинула пример нейронке, чтобы понять, что это за стилёк.'], 'bottom', frame('reel-style')),
    ('А круто было бы перенести это на мой трек',
     [], 'top', frame('reel-reference')),
    ('Героиня должна быть узнаваема',
     ['Оставила ей чёлку, очки и розовую тачку.'], 'bottom',
     frame_pair(('hero', 'Героиня в розовой машине во время погони'),
                ('end', 'Та же героиня в очках рядом с машиной'))),
    ('Под слова должен быть визуал',
     ['Пою про скорость, и начинается погоня. Дохожу до ускорителей, и у тачки появляется реактивная тяга.'], 'top', frame('sound')),
    # В комплекте для показа на позиции 08 используется png/video-slide.mp4.
    ('Вот что у меня получилось', ['Включи звук. Это 10 секунд «Демагогии».'], 'bottom', frame('story')),
    ('Если самому научиться',
     ['Если вы этому научитесь, сколько будет стоить такой снипет?'], 'top', ''),
    ('Хочешь такую систему под свои снипеты?',
     ['Пиши «СТУДИЯ» в директ. Покажу, как это сделать и как у меня это работает.'], 'bottom', frame('cta-round2')),
]

build_story10(D, slides)
