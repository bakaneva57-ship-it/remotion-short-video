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
.story-page .grid { grid-template-rows:minmax(0,1fr) }
.story-page .grid img { height:100%;min-height:0;object-fit:cover;object-position:center 38% }
.story-page .claude-mark { position:absolute;inset:auto 24px 24px auto;
 width:170px;height:170px;border-radius:28px;background:var(--paper) }
.story-page .claude-mark .logo { inset:17px;width:136px;height:136px }
.story-page .sample { gap:22px;padding:44px;color:#25212a }
.story-page .sample.with-mark { padding-bottom:110px }
.story-page .sample .bubble { max-width:100%;background:var(--paper) }
.story-page .sample-label { color:var(--accent);font-size:30px;font-weight:700 }
'''


def claude_mark():
    return f'<div class="claude-mark">{LOGO}</div>'


def outfits(*looks, claude=False):
    photos = ''.join(
        f'<img src="{(D / "src" / look).as_uri()}" alt="">'
        for look in looks
    )
    mark = claude_mark() if claude else ''
    return (f'<div class="zone"><div class="grid" style="grid-template-columns:'
            f'repeat({len(looks)},minmax(0,1fr))">{photos}</div>{mark}</div>')


def example(label, *lines, claude=False):
    bubbles = ''.join(f'<div class="bubble">{line}</div>' for line in lines)
    mark = claude_mark() if claude else ''
    return (f'<div class="visual sample{" with-mark" if mark else ""}">'
            f'<div class="sample-label">{label}</div>{bubbles}{mark}</div>')


items = [
    (story(outfits("looks-1119/floral.jpg", "looks-1119/black.jpg"),
           'Как я объяснила проблему с <em>Shein</em> на другом языке',
           ['Я живу во Вьетнаме. Когда с заказом что-то случилось, я открыла Claude в Chrome.'], order='cover'), 'Хук'),
    (story(outfits("looks-1119/light.jpg", "looks-1119/blue.jpg"),
           'Перевести первое сообщение я могу',
           ['Но поддержка ответит, и придётся переводить их ответ, свой, снова их. Я не хочу разбираться ни во вьетнамском языке, ни в английском.']), 'Языковой барьер'),
    (story(outfits("looks-1119/garment.jpg", "details-r4/chain-and-knit.jpg"),
           'Я объяснила Клоду всё по-русски',
           ['Рассказала своими словами, что у меня случилось с Shein. Как рассказала бы подруге.']), 'Что я рассказала'),
    (story(example('Пример запроса',
                   '«Вот что случилось с заказом. Объясни это в чате поддержки и расскажи мне по-русски, что они ответят».', claude=True),
           'Вот с чего я бы начала',
           ['Сначала описала бы, что случилось, потом попросила бы Клода написать в поддержку.']), 'Пример запроса'),
    (story(outfits("looks-1119/pink.jpg", "looks-1119/burgundy.jpg", claude=True),
           'В поддержку пошёл <em>Claude в Chrome</em>',
           ['Он по сути заходит, сам общается за меня и рассказывает мне новости.']), 'Claude в браузере'),
    (story(example('Как идёт переписка',
                   'Я объясняю, что случилось',
                   'Claude общается с поддержкой в Chrome',
                   'Claude пересказывает мне ответ по-русски', claude=True),
           'Кто с кем переписывается',
           ['Я говорю с Клодом. С поддержкой он общается сам.']), 'Как устроена переписка'),
    (story(outfits("details-r4/woven-bag.jpg", "details-r4/sandals.jpg"),
           'Спрашиваю: ну что там?',
           ['Claude пересказывает мне по-русски, что ответила поддержка и о чём они сейчас говорят.']), 'Что я получила'),
    (story(example('Что добавить в свой запрос',
                   'Что я ожидала получить',
                   'Что произошло с заказом',
                   'Что хочу спросить у поддержки'),
           'Что рассказать Клоду про заказ',
           ['Если будешь пробовать, начни с того, что ты знаешь про свой заказ.']), 'Как составить свой запрос'),
    (story(outfits("details-r4/ribbed-top.jpg", "details-r4/fleece-collar.jpg"),
           'А если нужно что-то решить, я выберу сама',
           ['Если поддержка предложит поменять что-то в заказе, я попрошу Клода сначала пересказать варианты.']), 'Где решаю я'),
    (story(outfits("looks-1119/scarf-detail.jpg", "looks-1119/brown.jpg"),
           'Хочешь посмотреть, как я работаю с Claude?',
           ['Напиши <em>«СТУДИЯ»</em> в директ. Эту историю я тоже наговорила голосом.']), 'Призыв'),
]

if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
