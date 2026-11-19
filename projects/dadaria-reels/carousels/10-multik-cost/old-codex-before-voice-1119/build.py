#!/usr/bin/env python3
"""Карусель о стоимости анимации на примере черновика Too Slow."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
from heardlib import B, build
from approved_layout import palette, screen
from story_layout import story

palette('#fff8ee', '#f3e9e3', '#9c3054', '#ffd3e6')
B.CSS += """
.story-page .budget{display:grid;align-content:center;padding:38px}
.budget table{width:100%;border-collapse:collapse;font-size:36px;text-align:left}
.budget th,.budget td{padding:22px 12px;border-bottom:2px solid #d5bdb5}
.budget th{color:#9c3054}
.budget td:not(:first-child){text-align:center;color:#615052}
"""


def frame(name):
    return screen(D / 'src' / f'{name}.jpg')

budget = (
    '<div class="visual budget"><table data-block>'
    '<thead><tr><th>Этап</th><th>Время</th><th>Деньги</th></tr></thead><tbody>'
    + ''.join(f'<tr><td>{stage}</td><td>···</td><td>···</td></tr>' for stage in (
        'Сценарий и рефы', 'Персонаж и кадры', 'Попытки и анимация', 'Звук и монтаж',
    ))
    + '</tbody></table></div>'
)

items = [
    (story(frame('cover'), 'Как посчитать стоимость <em>мультика</em>?',
           ['На 10-секундной пробе Too Slow покажу, из чего я бы собрала смету.'],
           order='cover'), 'Хук'),
    (story(frame('story'), 'Сначала я выбрала кусок трека',
           ['В черновике Too Slow фраза про скорость стала погоней, а строчка про ускорители подсказала кадр с ракетой.'], order='top'), 'Сценарий'),
    (story(frame('hero'), 'Героиню надо узнать в каждом кадре',
           ['Очки, чёлка, розовая тачка. Если переделывать героиню в каждом плане, на это уйдут и время, и новые попытки.'], order='bottom'), 'Персонаж'),
    (story(frame('motion'), 'Я бы считала все попытки',
           ['Если делать сцены через генератор, в смету идут и отбракованные дубли. В этой пробе движение собрано кодом, поэтому расход кредитов по ней посчитать не могу.']), 'Попытки и анимация'),
    (story(frame('sound'), 'После анимации остаётся монтаж',
           ['В Too Slow слова появляются под трек. Я бы заложила в смету и время на то, чтобы увязать движение, звук и надписи.'], order='bottom'), 'Звук и монтаж'),
    (story(budget,
           'Что записать перед стартом',
           ['Для каждой строки сделай две колонки: сколько ушло времени и сколько ты заплатила. Так будет из чего собрать итог.']), 'Смета'),
    (story(frame('end'), 'Сначала посчитай <em>10 секунд</em>',
           ['Сохрани список и попробуй на одной сцене, которую тебе правда хочется сделать. Для Too Slow у меня нет подтверждённой суммы.'], order='bottom'), 'Сохранение'),
]

if __name__ == '__main__':
    build(D, items, __doc__)
