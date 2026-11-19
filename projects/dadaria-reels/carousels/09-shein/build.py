#!/usr/bin/env python3
"""09-shein: как Claude в Chrome общается с поддержкой Shein."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
from heardlib import B, LOGO, build
from approved_layout import palette
from story_layout import story

palette('#fcf4f4', '#f1e3e4', '#8b3456', '#ffc8de')
B.CSS += '''
.story-page .look { height:100%;min-height:0;background:var(--mat) }
.story-page .outfit-logo { position: absolute; inset: auto 24px 24px auto;
 width: 108px; height: 108px; border-radius: 22px; background: #fcf4f4 }
.story-page .outfit-logo .logo { inset: 14px; width: 80px; height: 80px }
'''


def outfits(*looks, logo=False):
    cells = ''.join(
        f'<div class="look"><img src="{(D / "src/looks-1119" / (look + ".jpg")).as_uri()}" '
        'style="object-fit:contain;object-position:50% 50%"></div>'
        for look in looks
    )
    mark = f'<div class="outfit-logo">{LOGO}</div>' if logo else ''
    return (f'<div class="zone"><div class="grid" style="grid-template-columns:repeat({len(looks)},minmax(0,1fr));'
            f'grid-template-rows:minmax(0,1fr)">{cells}</div>{mark}</div>')


items = [
    (story(outfits("floral", "scarf"),
           'Как я объяснила проблему с <em>Shein</em> на другом языке',
           ['Я живу во Вьетнаме. Когда с заказом что-то случилось, я открыла Claude в Chrome.'], order='cover'), 'Хук'),
    (story(outfits("denim", "blue"),
           'Перевести первое сообщение я могу',
           ['Но поддержка ответит, и придётся переводить их ответ, свой, снова их. Я не хочу разбираться ни во вьетнамском языке, ни в английском.'], order='top'), 'Языковой барьер'),
    (story(outfits("scarf-detail", "garment"),
           'Я объяснила Клоду всё по-русски',
           ['Рассказала своими словами, что у меня случилось с Shein. Как рассказала бы подруге.'], order='top'), 'Что я рассказала'),
    (story(outfits("wide-leg", "black-sport", logo=True),
           'В поддержку пошёл <em>Claude в Chrome</em>',
           ['Он по сути заходит, сам общается за меня и рассказывает мне новости.'], order='top'), 'Claude в браузере'),
    (story(outfits("burgundy", "brown"),
           'Спрашиваю: ну что там?',
           ['Claude пересказывает мне по-русски, что ответила поддержка и о чём они сейчас говорят.'], order='top'), 'Новости по-русски'),
    (story(outfits("pink", "black"),
           'Вот с чего я бы начала',
           ['Пример запроса: «Вот что случилось с заказом. Объясни это в чате поддержки и расскажи мне по-русски, что они ответят».'], order='top'), 'Пример запроса'),
    (story(outfits("denim-full", "graphic"),
           'А если нужно что-то решить, я выберу сама',
           ['Если поддержка предложит поменять что-то в заказе, я попрошу Клода сначала пересказать варианты.'], order='top'), 'Где решаю я'),
    (story(outfits("evening", "blue"),
           'Хочешь посмотреть, как я работаю с Claude?',
           ['Напиши <em>«СТУДИЯ»</em> в директ. Эту историю я тоже наговорила голосом.'], order='top'), 'Призыв'),
]

if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
