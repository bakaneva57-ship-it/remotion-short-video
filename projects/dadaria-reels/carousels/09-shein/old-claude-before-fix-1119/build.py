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
    visual = grid([(photo(number), position) for number, position in looks])
    if logo:
        visual = visual.replace('</div></div>', f'</div><div class="outfit-logo">{LOGO}</div></div>', 1)
    return visual


items = [
    (story(ph(photo('7742'), '50% 46%'),
           'Проблема с <em>Shein</em>. Как объяснить её поддержке на другом языке?',
           ['Я живу во Вьетнаме. Когда с заказом что-то случилось, я открыла Claude в Chrome.'], order='cover'), 'Хук'),
    (story(outfits(('4415', '50% 84%'), ('2944', '50% 85%')),
           'Перевести первое сообщение я могу',
           ['А если поддержка задаст вопрос, придётся опять переводить и их ответ, и свой. Вот в эту переписку я и не хотела лезть.'], order='bottom'), 'Языковой барьер'),
    (story(ph(photo('9522'), '50% 76%'),
           'Я объяснила Клоду всё по-русски',
           ['Рассказала своими словами, что у меня случилось с Shein. Как рассказала бы подруге.'], order='top'), 'Что я рассказала'),
    (story(outfits(('5870', '50% 100%'), ('6807', '50% 100%'), logo=True),
           'В поддержку пошёл <em>Claude в Chrome</em>',
           ['Он открывает чат в браузере и сам общается за меня.'], order='bottom'), 'Claude в браузере'),
    (story(outfits(('3022', '48% 100%'), ('3108', '54% 100%')),
           'Я могу спросить: «Ну что там?»',
           ['Claude пересказывает мне по-русски, что ответила поддержка и о чём они сейчас говорят.'], order='top'), 'Новости по-русски'),
    (story(ph(photo('1621'), '50% 76%'),
           'Вот с чего я бы начала',
           ['Пример запроса: «Вот что случилось с заказом. Объясни это в чате поддержки и расскажи мне по-русски, что они ответят».'], order='bottom'), 'Пример запроса'),
    (story(outfits(('9118', '48% 100%'), ('5513', '50% 100%')),
           'А если нужно что-то решить, я выберу сама',
           ['Если поддержка предложит поменять что-то в заказе, я попрошу Клода сначала пересказать варианты.'], order='top'), 'Где решаю я'),
    (story(ph(photo('7649'), '50% 62%'),
           'Хочешь посмотреть, как я работаю с Claude?',
           ['Напиши <em>«СТУДИЯ»</em> в директ. Эту историю я тоже наговорила голосом.'], order='bottom'), 'Призыв'),
]

if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
