"""Карусель 06 по голосовой правке ev-20261119-151333-592a. v2: эмоция, до/после, человеческий опыт."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story

palette('#f5f7fc', '#e5eaf3', '#324e91', '#bcd4ff')
B.CSS += """
.story-page:not(.type) .tb h2 {font:400 58px/1.1 Anticva,Georgia,serif}
.story-page:not(.cover) {padding-top:160px}
.story-page .visual.photo img {object-fit:cover;object-position:center 43%}
.story-page .visual.studio {background:transparent}
.story-page.studio-focus{justify-content:center;gap:60px}
.story-page.studio-focus .studio{flex:none;margin-inline:-16px;width:calc(100% + 32px);
 border:3px solid var(--accent);border-radius:18px}
.story-page.studio-focus .studio img{width:100%;height:100%;object-fit:cover}
.story-page.studio-focus .timeline{aspect-ratio:4.1}
.story-page.studio-focus .timeline img{object-position:left bottom}
.story-page.studio-focus .editor{aspect-ratio:2.05}
.story-page.studio-focus .editor img{object-position:left bottom}
"""


def photo(name):
    return screen(D / 'src' / name).replace('class="visual"', 'class="visual photo"')


def studio_focus(path, title, paragraphs, *, panel):
    visual = screen(path.resolve(strict=True)).replace('class="visual"', f'class="visual studio {panel}"')
    return story(visual, title, paragraphs).replace('class="story-page"', 'class="story-page studio-focus"', 1)


items = [
    # 01 — хук
    (story(photo('gallery-1119/day-outside.jpg'),
           'Честно, я всегда хейтила автоматизации', [
               'Боялась: ролик получится как у всех. Вот как я передумала.',
           ], order='cover'), 'Хук'),

    # 02 — шаблоны (TODO: нужен скрин с YouTube/Reddit: пример шаблонного рилса)
    (story(None, 'Шаблонный ролик — это видно сразу', [
        'Одни и те же склейки. Одни и те же титры. Только тема другая.',
        'Смотришь — и кажется, что видел это сто раз.',
    ]), 'Как выглядят шаблоны'),

    # 03 — боль
    (story(photo('gallery-1119/work-table.jpg'),
           'Монтаж одного ролика — 2–3 часа', [
               'Снимать надо много. Монтировать — вручную.',
               'Пять роликов в неделю = вся неделя уходит только на это.',
           ]), 'Цена ручного монтажа'),

    # 04 — монтажёрка
    (story(photo('gallery-1119/glasses.jpg'),
           'Нашла монтажёрку. Задачи отправляла в Telegram', [
               'Это работало. Но она ушла в декрет.',
               'Искать нового человека и объяснять всё с нуля — не хотела.',
           ]), 'Что пробовала'),

    # 05 — поворот
    (story(photo('gallery-1119/winter.jpg'),
           'Тогда обновился Клод', [
               'Появился Claude Code. Opus 4. Новый уровень.',
               'Решила попробовать ещё раз. Только теперь я сама создаю систему и управляю ей.',
           ]), 'Поворот'),

    # 06 — три шага
    (studio_focus(D / 'src/studio-montage.png',
                  'Три шага', [
                      'Объясняю голосом, что нужно сделать.',
                      'Смотрю первую версию.',
                      'Говорю, что поправить.',
                  ], panel='editor'), 'Три шага'),

    # 07 — таймлайн
    (studio_focus(D / 'src/studio-timeline-round2.jpg',
                  'Вот мой таймлайн в Студии', [
                      'Прохожусь по кадрам и смотрю, что получилось.',
                      'Первая сборка уже там — не надо ждать.',
                  ], panel='timeline'), 'Таймлайн'),

    # 08 — до/после
    (story(None, 'Раньше — 2–3 часа на первую сборку', [
        'Теперь — Студия собирает первую версию за 20 минут.',
        'Дальше я правлю сама. Это уже другой разговор.',
    ]), 'До и после'),

    # 09 — честная оговорка
    (story(None, 'Сил это не всегда экономит', [
        'Систему всё ещё настраиваю. Иногда это дольше, чем сделать самой.',
        'Но результат вижу сразу. И это меняет всё.',
    ]), 'Честная оговорка'),

    # 10 — промпт (actionable)
    (story(None, 'Вот промпт, который я даю Студии', [
        '«Убери длинные паузы. Сохрани порядок фраз и паузы по смыслу. Собери черновик.»',
        'Дай этот промпт на короткий кусок своей речи. Послушай склейки.',
        'Если фраза звучит обрубленно — попроси вернуть паузу.',
    ]), 'Промпт'),

    # 11 — CTA
    (story(None, 'Хочешь посмотреть, как это работает у меня?', [
        'Напиши в директ <em>«СТУДИЯ»</em>. Покажу свой процесс.',
    ]), 'Призыв'),
]
