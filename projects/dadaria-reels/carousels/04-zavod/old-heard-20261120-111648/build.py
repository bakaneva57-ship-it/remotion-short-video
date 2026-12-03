#!/usr/bin/env python3
"""04 «Завод». Каркас монтажной студии по её правкам от 18.11."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))

from approved_layout import B, comparison, palette, screen
from heardlib import M
from story_layout import build_story10

palette('#fbf7f2', '#ecd5d8', '#8a442d', '#ffcfac')
B.CSS += """
.story-page:not(:has(.visual)){justify-content:center;padding-bottom:180px}
.story-page .visual img,.story-page .visual.split img{object-fit:contain}
.story-page .visual.split{background:transparent}
"""

E = D / 'src/evidence-1118'
A = D / 'src/author1515'
P = M / 'photo-pool/gallery-1119'


def photo(name):
    return screen(P / name).replace('class="visual"', 'class="visual photo"')


slides = [
    ('Я собрала студию, не будучи программистом', [], 'cover', photo('IMG_0409.jpg')),
    ('Я в целом люблю монтировать', ['Но очень много контента надо выпускать.'], 'bottom', photo('IMG_0405.jpg')),
    ('Какая боль у меня была?', ['Боль была с монтажом. Не всегда какие-то форматы попробуешь.'], 'top', ''),
    ('А с монтажёрами тоже тема', ['Я поняла, что тут всё равно нужен человек.'], 'bottom', ''),
    ('Я делегировала задачу', ['Каждое утро директор присылает варианты чужих роликов. Дала задание Claude искать ролики у конкурентов.'], 'top', screen(E / '02-topics.png')),
    ('Мы согласовываем сценарий', ['Я проговариваю голосом, что хочу сказать. Если я делаю Reels, то загружаю пример монтажа.'], 'bottom', screen(E / '03-montage.png')),
    ('Вот пример. Вот как у меня получилось', ['Слева пример монтажа, справа мой ролик. В профиле можно посмотреть больше.'], 'top', comparison(A / 'reference-ugc.jpg', A / 'result-ugc.jpg')),
    ('Потом автопроверка', ['Объясняю голосом, что хочу поменять. Дальше уже описание.'], 'bottom', screen(E / '04-check-details.png')),
    ('Нейронка сама по себе не сделает', ['Я решила быть тем самым менеджером, который эту систему создаёт и управляет.'], 'top', screen(E / '05-feedback.png')),
    ('Какую задачу ты хочешь передать?', ['Напиши «СТУДИЯ» в директ и расскажи, что хочешь. Покажу, как это работает.'], 'bottom', screen(E / '07-start.png')),
]


if __name__ == '__main__':
    build_story10(D, slides, html_only='--html-only' in sys.argv[1:])
