"""Карусель 06 по голосовой правке ev-20261119-151333-592a."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import B, palette, screen
from heardlib import M, build
from story_layout import note, story

palette('#f5f7fc', '#e5eaf3', '#324e91', '#bcd4ff')
B.CSS += """
.story-page .visual.photo img {object-fit:cover;object-position:center 43%}
.story-page .visual.studio {flex:none;margin:auto 0;background:transparent}
.story-page .visual.studio img {width:100%;height:auto}
.story-page .visual.code-mark img {width:240px;height:auto;margin:auto}
.story-page .visual.code-mark {display:flex;background:transparent}
.story-page .compare {display:grid;grid-template-columns:1fr 1fr;gap:22px;flex:1}
.story-page .compare div {display:flex;flex-direction:column;justify-content:center;
 gap:22px;background:var(--mat);border-radius:20px;padding:34px;font-size:36px;line-height:1.4}
.story-page .compare b {font:48px Anticva,Georgia,serif}
.story-page .steps {gap:16px;text-align:left;padding:40px}
.story-page .steps div {font-size:42px}
"""


def photo(name):
    return screen(D / 'src' / f'IMG_{name}.jpg').replace('class="visual"', 'class="visual photo"')


def studio(name):
    return screen(D / 'src' / name).replace('class="visual"', 'class="visual studio"')


def comparison(before, after):
    return (f'<div class="compare"><div><b>Раньше</b>{before}</div>'
            f'<div><b>Сейчас</b>{after}</div></div>')


CLAUDE = screen(M / 'clip-inserts/tf-content/01/claude-official.png').replace(
    'class="visual"', 'class="visual code-mark"'
)
STEPS = ('<div class="visual note-panel steps">'
         '<div><b>1.</b> Объясняю задачу голосом</div>'
         '<div><b>2.</b> Смотрю первую версию</div>'
         '<div><b>3.</b> Говорю, что поправить</div></div>')

items = [
    (story(photo('8133'), 'Честно, я всегда хейтила автоматизации', [
        'Боялась, что и мой ролик получится как у всех.',
    ], order='cover'), 'Хук'),
    (story(comparison('Одни и те же склейки', 'Другой текст, те же титры')
           .replace('<b>Раньше</b>', '<b>Один ролик</b>').replace('<b>Сейчас</b>', '<b>Другой ролик</b>'),
           'Когда ролики как под копирку', [
        'Вот что меня бесит в шаблонах: меняется тема, а у ролика всё та же форма.',
    ]), 'Что раздражало в шаблонах'),
    (story(photo('8052'), 'Я люблю монтировать', [
        'Но когда собираю всё руками, на пробы других форматов уже меньше сил. Поэтому я пробовала отдавать монтаж.',
    ]), 'Что болело'),
    (story(photo('8543'), 'Задачи и файлы отправляла в Telegram', [
        'Но монтажёрка ушла в декрет. Пришлось бы искать человека и объяснять всё заново.',
    ]), 'Что пробовала'),
    (story(CLAUDE, 'С Claude Code я попробовала ещё раз', [
        'Полгода назад я уже пробовала нейронки. В этот раз дошла до того, что отдала Студии часть первой сборки.',
    ]), 'Поворот'),
    (story(studio('studio-timeline-round2.jpg'), 'Здесь видна дорожка с кадрами', [
        'Отдаю Студии часть монтажа. Здесь могу пройтись по кадрам и посмотреть, что получилось.',
    ]), 'Фрагмент таймлайна'),
    (story(STEPS, 'От задачи до правки', [
        'Так я могу сказать, что оставить, а что пересобрать.',
    ]), 'Три шага'),
    (story(comparison('Сама собирала первую версию или ждала монтажёрку.',
                      'Получаю первую сборку куска от Студии и могу сразу её посмотреть.'),
           'Первая сборка появляется быстрее', []), 'До и после'),
    (story(photo('7772'),
           'Время на сборке экономлю', [
        'А силы пока не всегда. Систему всё ещё приходится настраивать.',
    ]), 'Честная оговорка'),
    (story(note('Убери длинные паузы из этого видео. Сохрани порядок фраз и паузы, которые нужны по смыслу. Собери черновик'),
           'Попробуй на одном куске речи', [
        'Открой Claude Code в проекте, где уже настроена нарезка видео. Дай путь к короткому файлу с речью и этот промпт.',
        'Послушай склейки. Если фраза звучит обрубленно, попроси вернуть паузу в этом месте.',
    ]), 'Проба на одном фрагменте'),
    (story(photo('8408'), 'Хочешь посмотреть, как у меня это работает?', [
        'Напиши в директ <em>«СТУДИЯ»</em>. Покажу, как отдаю ей часть монтажа.',
    ]), 'Призыв'),
]
