#!/usr/bin/env python3
"""03 «Студия» по голосовой правке от 19.11.2026."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen, slide
from heardlib import M, build, ph

palette('#fbf7f2', '#efe5de', '#8a442d', '#ffcfac')
B.CSS += """
.story-page .tb h2,.story-page .tb p{color:#111}
.story-page .tb p span{background:none;color:inherit;padding:0;border-radius:0}
.story-page .visual,.story-page .zone{background:transparent}
.story-page .visual.with-caption{display:flex;flex-direction:column;gap:8px}
.story-page .visual.with-caption img{flex:1;min-height:0;height:auto}
.story-page figcaption{text-align:center;font-size:26px;color:#45403d}
.story-page.text-only{justify-content:center}
.story-page.text-only .brand-sticker{align-self:flex-start}
.story-page .brand-sticker{width:100px;height:100px;object-fit:contain}
"""

MARCH_PORTRAIT = 'gallery-1119/IMG_6546.jpg'
CLAUDE_MARK = M / 'clip-inserts/tf-content/01/claude-official.png'
FEEDBACK = D.parent / '04-zavod/src/evidence-1118/05-feedback.png'
READY = D / 'src/ready-card-full.png'
LECTURE = screen(D / 'src/IMG_4683.jpg').replace(
    'class="visual"', 'class="visual with-caption"'
).replace('</figure>', '<figcaption>Иллюстрация: кадр с лекции</figcaption></figure>')


def page(title, body, *, visual='', claude=False, cover=False):
    content = slide(visual, title, body, cover=cover and bool(visual))
    if not visual:
        content = content.replace('class="story-page"', 'class="story-page text-only"', 1)
    if claude:
        sticker = f'<img class="brand-sticker" src="{CLAUDE_MARK.as_uri()}" alt="Claude">'
        content = content.removesuffix('</section>') + sticker + '</section>'
    return content


items = [
    (page('Я устала страдать от человеческой безответственности',
          ['Поэтому я теперь работаю с Claude.'],
          visual=ph(MARCH_PORTRAIT, '50% 40%'), claude=True, cover=True), 'Хук'),
    (page('Я еле обработала 80 человек',
          ['У меня был свой интенсив. Тогда я ещё пыталась справиться одна.'],
          visual=LECTURE),
     'Актуализация проблемы'),
    (page('На следующий поток пришло 120',
          ['Мне нужна была команда. Я пыталась её набирать, хотя не так хорошо умею работать в команде.']),
     'Ситуация'),
    (page('Мне помог друг, которого я знала шесть лет',
          ['Близкий друг. Но он меня всё равно кинул. Уже полгода обещает выплатить мне деньги и до сих пор этого не сделал.']),
     'Что пошло не так'),
    (page('У меня начались проблемы с доверием',
          ['Выстроить все эти отношения и так непросто. После такого опыта ещё сложнее.']),
     'Что я почувствовала'),
    (page('Осенью я открыла для себя вайб-кодинг',
          ['Начала разбираться с Claude Code. И оказалось, что я очень многое могу передать нейронкам.'],
          visual=screen(D / 'src/IMG_8070.jpg'), claude=True),
     'Поворот'),
    (page('Я всё ещё хочу строить с людьми',
          ['Но многое из того, на чём у нас были конфликты, можно попробовать упаковать в бота.'],
          claude=True),
     'Идея'),
    (page('Пока всё работает довольно медленно',
          ['Вот даже эту карусель я уже просила поправить, а правки так и не внесли. Во многих процессах мне всё ещё нужен человек.']),
     'Что не очень работает'),
    (page('А вы верите, что бот примет правильное решение?',
          ['Возьмите одну задачу, на которой вы часто спорите. По каким правилам вы бы сами решили, что делать?']),
     'Как примерить на себя'),
    (page('Поэтому я сделала себе Студию',
          ['Открываю ролик, смотрю, что получилось, и могу наговорить правку голосом.'],
          visual=screen(FEEDBACK)),
     'Как я сделала'),
    (page('Вот мой ролик в Студии',
          ['Вот что у меня уже есть. И я уже знаю, как поставить задачу на автомонтаж Reels.'],
          visual=screen(READY)),
     'Что получила'),
    (page('Хотите, я вам покажу?',
          ['Напишите «СТУДИЯ» в директ. Покажу, что у меня работает, а что пока не очень.',
           'Эту историю я наговорила голосом.']),
     'Призыв к действию'),
]


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
