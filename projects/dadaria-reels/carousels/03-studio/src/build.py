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
.story-page .tb p span{background:none;color:inherit;padding:0;border-radius:0}
.story-page:not(:has(.visual,.zone)){justify-content:center;padding-bottom:180px}
.story-page .visual,.story-page .zone{background:transparent}
.story-page .visual.photo img{object-fit:cover}
.story-page .visual.evidence{display:grid;place-items:center}
.story-page .visual.evidence img{max-height:100%;min-height:0;object-fit:contain}
.story-page .brand-sticker{position:absolute;right:88px;bottom:94px;
 width:108px;height:108px;object-fit:contain;background:#fbf7f2;border-radius:18px}
"""

CLAUDE_MARK = M / 'clip-inserts/tf-content/01/claude-official.png'


def photo(name):
    return screen(M / 'photo-pool' / 'gallery-1119' / name).replace('class="visual"', 'class="visual photo"')


def photo3(name):
    return screen(D / 'src3' / name).replace('class="visual"', 'class="visual photo"')


def photo2(name):
    return screen(D / 'src2' / name).replace('class="visual"', 'class="visual photo"')


def evidence(name):
    return screen(D / 'src' / f'{name}.jpg').replace('class="visual"', 'class="visual evidence"')


def page(title, body, visual, *, claude=False, cover=False):
    content = slide(visual, title, body, cover=cover)
    if claude:
        sticker = f'<img class="brand-sticker" src="{CLAUDE_MARK.as_uri()}" alt="Claude">'
        content = content.removesuffix('</section>') + sticker + '</section>'
    return content


items = [
    (page('Я устала страдать от человеческой безответственности',
          ['Поэтому я теперь работаю с Claude.'],
          ph('gallery-1119/IMG_6546.jpg', '50% 40%'), claude=True, cover=True), 'Хук'),
    (page('Я еле обработала 80 человек',
          ['У меня был свой интенсив. Тогда я ещё пыталась справиться одна.'],
          photo('IMG_0096.jpg')), 'Первый поток'),
    (page('На следующий поток пришло 120',
          ['Одной уже было сложно. Поэтому я стала набирать команду.'],
          photo2('0329.jpg')), 'Понадобилась команда'),
    (page('Мне помог друг, которого я знала шесть лет',
          ['Но он меня кинул. Уже полгода обещает выплатить мне деньги. До сих пор не выплатил.'],
          photo('IMG_0587.jpg')), 'Что пошло не так'),
    (page('После такого сложно снова доверять',
          ['Мне и так непросто выстраивать отношения в команде.'],
          photo3('IMG_9485-sharp.jpg')).replace('class="story-page"', 'class="story-page portrait-background"', 1), 'Доверие'),
    (page('Осенью я открыла для себя вайб-кодинг',
          ['Начала разбираться с Claude Code. И оказалось, что часть задач можно отдать нейронкам.'],
          photo3('gm45.jpg'), claude=True), 'Поворот'),
    (page('Я всё ещё хочу строить с людьми',
          ['Но задачи, на которых мы спорили, можно попробовать упаковать в бота.'],
          photo3('IMG_0014.jpg'), claude=True), 'Что можно передать'),
    (page('Пока всё работает медленно',
          ['Claude ошибается, и на некоторых задачах мне всё ещё нужен человек.'],
          '', claude=True),
     'Где нужен человек'),
    (page('Результат я всё равно проверяю сама',
          ['Возьми одну задачу, из-за которой у тебя в команде часто спорят. Как ты поймёшь, что бот сделал её правильно?'],
          ''),
     'Как примерить на себя'),
    (page('Поэтому я сделала себе Студию',
          ['Например, правки к каруселям вижу на доске. Сначала проверяю их, потом берусь за новые.'],
          evidence('studio-board-round3')), 'Правки на доске'),
    (page('Вот карточка готового ролика',
          ['На ней видны статус «Выложила» и площадки. Отсюда я вижу, что уже вышло.'],
          evidence('studio-ready-round3')), 'Что получилось'),
    (page('Хочешь, покажу Студию?',
          ['Напиши «СТУДИЯ» в директ. Покажу, что у меня работает, а что пока не очень.'],
          photo('IMG_6021.jpg'), claude=True).replace('class="story-page"', 'class="story-page portrait-background"', 1),
     'Призыв'),
]


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
