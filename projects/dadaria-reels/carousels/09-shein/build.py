#!/usr/bin/env python3
"""09-shein: как Claude в Chrome общается с поддержкой Shein."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
from heardlib import B, LOGO, build, grid, ph
from approved_layout import palette
from story_layout import story

palette('#fcf4f4', '#f1e3e4', '#8b3456', '#ffc8de')
B.CSS += '''
.story-page .outfit-logo { position: absolute; inset: auto 24px 24px auto;
 width: 108px; height: 108px; border-radius: 22px; background: #fcf4f4 }
.story-page .outfit-logo .logo { inset: 14px; width: 80px; height: 80px }
'''


def photo(number):
    return (D / f'src/IMG_{number}.jpg').as_uri()


def outfits(*looks, logo=False):
    """looks: (номер, позиция[, масштаб, точка масштаба]); масштаб > 1 — крупный план вещи без лица"""
    cells = ''
    for look in looks:
        number, position = look[0], look[1]
        zoom = f'transform:scale({look[2]});transform-origin:{look[3]};' if len(look) > 2 else ''
        cells += (f'<div style="overflow:hidden;min-height:0;position:relative"><img src="{photo(number)}" '
                  f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{position};{zoom}"></div>')
    cols = 'minmax(0,1fr) ' * len(looks)
    visual = (f'<div class="zone"><div class="grid" style="grid-template-columns:{cols};'
              f'grid-template-rows:minmax(0,1fr)">{cells}</div></div><div class="fade"></div>')
    if logo:
        visual = visual.replace('</div></div>', f'</div><div class="outfit-logo">{LOGO}</div></div>', 1)
    return visual


items = [
    (story(ph(photo('7742'), '50% 46%'),
           'Проблема с <em>Shein</em>. Как объяснить её поддержке на другом языке?',
           ['Я живу во Вьетнаме. Когда с заказом что-то случилось, я открыла Claude в Chrome.'], order='cover'), 'Хук'),
    (story(ph(photo('4415'), '50% 78%'),
           'Перевести первое сообщение я могу',
           ['Но поддержка ответит, и придётся переводить их ответ, свой, снова их. В такую переписку я лезть не хотела.'], order='bottom'), 'Языковой барьер'),
    (story(ph(photo('9522'), '50% 76%'),
           'Я объяснила Клоду всё по-русски',
           ['Рассказала своими словами, что у меня случилось с Shein. Как рассказала бы подруге.'], order='top'), 'Что я рассказала'),
    (story(ph(photo('9118'), '50% 62%'),
           'В поддержку пошёл <em>Claude в Chrome</em>',
           ['Он открывает чат в браузере и сам общается за меня.'], order='bottom'), 'Claude в браузере'),
    (story(ph(photo('7649'), '50% 62%'),
           'Спрашиваю: ну что там?',
           ['Claude пересказывает мне по-русски, что ответила поддержка и о чём они сейчас говорят.'], order='top'), 'Новости по-русски'),
    (story(ph(photo('3022'), '50% 70%'),
           'Вот с чего я бы начала',
           ['Пример запроса: «Вот что случилось с заказом. Объясни это в чате поддержки и расскажи мне по-русски, что они ответят».'], order='bottom'), 'Пример запроса'),
    (story(ph(photo('5513'), '50% 70%'),
           'А если нужно что-то решить, я выберу сама',
           ['Если поддержка предложит поменять что-то в заказе, я попрошу Клода сначала пересказать варианты.'], order='top'), 'Где решаю я'),
    (story(ph(photo('1621'), '50% 50%'),
           'Хочешь посмотреть, как я работаю с Claude?',
           ['Напиши <em>«СТУДИЯ»</em> в директ. Эту историю я тоже наговорила голосом.'], order='bottom'), 'Призыв'),
]

if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
