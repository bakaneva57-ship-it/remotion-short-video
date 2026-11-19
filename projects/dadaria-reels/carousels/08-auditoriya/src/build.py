#!/usr/bin/env python3
"""08 «Аудитория»: личный опыт, доверие и работа в Студии."""

import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))
from heardlib import B, build
from approved_layout import palette, screen
from story_layout import story

palette('#f8f5f0', '#ece8df', '#954230', '#ffbca8')
B.CSS += """
.story-page .visual.photo img {object-fit:cover;object-position:center 44%}
.story-page .visual.studio-screen{display:grid;place-items:center;background:transparent}
.story-page .visual.studio-screen img{min-height:0;max-height:100%;object-fit:contain}
.story-page .visual.studio-screen.fill{display:block;overflow:hidden}
.story-page .visual.studio-screen.fill img{width:100%;height:100%;max-height:none;object-fit:cover;object-position:var(--pos,50% 0%);border-radius:18px}
.story-page .visual.studio-screen.zoom img{margin:0!important;transform:none!important;position:relative;left:0;width:175%;height:auto;max-width:none;object-fit:initial}
.story-page .visual.studio-screen.bright img{filter:brightness(1.35) contrast(1.05)}
.story-page .visual.studio-screen.pair{grid-template-rows:minmax(0,3fr) minmax(0,2fr);gap:16px;align-content:start}
.story-page .visual.metric strong{position:absolute;left:38px;bottom:36px;padding:14px 28px;
 color:#fffaf1;background:#49262c;border-radius:16px;font:400 86px/1 Anticva,Georgia,serif}
.story-page.portrait-background .tb {max-width:820px;margin:auto 0 0;
 background:#fffaf1;padding:34px 42px;border-radius:24px;z-index:1}
.story-page.portrait-background .visual {position:absolute;inset:0;width:100%;height:100%;border-radius:0}
.story-page.portrait-background .visual img {object-fit:cover;object-position:center 37%}
"""


def photo(name):
    return screen(D / 'src' / f'IMG_{name}.jpg').replace('class="visual"', 'class="visual photo"')


def studio_slide(file, title, copy, *, detail=None, fill=None, zoom=False):
    # 20.11 Критик: скрины 6, 8, 10 мелкие → fill='x% y%' кадрирует скрин на всё окно
    frames = screen(D / 'src' / file).replace('class="visual"', 'class="visual studio-screen' + (' bright' if 'plan' in file else '') + (' zoom' if zoom else '') + (' fill" style="--pos:' + fill if fill else '') + '"')
    if detail:
        frames = frames.replace('studio-screen"', 'studio-screen pair"').replace(
            '</figure>', f'<img src="{(D / "src" / detail).as_uri()}" alt=""></figure>')
    return story(frames, title, [copy])


AUDIENCE_IMAGE = photo('9562-round3').replace('visual photo', 'visual photo metric').replace(
    '</figure>', '<strong>100 000</strong></figure>')


items = [
    (story(photo('8400'), '<em>От 5 млн охвата в месяц.</em> А с кем я сблизилась?', [
        'Я смотрела на цифру. Но она не отвечала на этот вопрос.',
    ], order='cover'), 'Хук'),
    (story(AUDIENCE_IMAGE,
           'Люди приходили на один тип фото', [
        'У моей знакомой было 100 000 подписчиков. Они приходили на красивые, сексуализированные фото. Она рассказывала, что на другой контент эти люди уже не приходили.',
    ]), 'Пример знакомой'),
    (story(photo('7099'), 'У меня была своя гонка за охватом', [
        'Посты видело много людей. Но реальных связей у меня от этого не появлялось.',
    ]), 'Мой опыт'),
    (story(photo('2293'), 'А теперь представь <em>3 000 подписчиков</em>', [
        'Пусть среди них всего несколько человек, с которыми можно переписываться, делиться своим и выстраивать доверие.',
    ]), 'Поворот'),
    (story(photo('9702'), 'С кем я хочу разговаривать?', [
        'Вот о чём мне интереснее подумать перед постом.',
    ]).replace('class="story-page"', 'class="story-page portrait-background"', 1), 'Кому я пишу'),
    (studio_slide('studio-plan-zoom.jpg', 'Вот как я работаю над постами в Студии',
                  'Часть сборки отдаю Студии. Сама смотрю, что получилось и что поправить.'), 'Переход к Студии'),
    (studio_slide('critic-1119/player.png', 'Открываю сборку ролика',
                  'Смотрю монтаж и подписи. Если вижу, что поменять, перехожу к нужной секунде.'), 'Ролики: просмотр'),
    (studio_slide('studio-timeline-round3.jpg', 'Правку привязываю к нужной секунде',
                  'На таймлайне видно, в каком месте ролика я нахожусь. Отдельно в плане у меня стоит задача сохранять правки при выходе из черновика.',
                  detail='studio-revision-round3.jpg'), 'Ролики: таймлайн и правки'),
    (studio_slide('studio-carousel-task-round3.jpg', 'А для карусели сначала собираю историю',
                  'Рассказываю голосом, как было. На доске у меня есть отдельная задача для каруселей из моих фото.', fill='0% 0%'), 'Карусели: задача и история'),
    (studio_slide('studio-carousel-cover-round3.jpg', 'Потом смотрю, как рассказ лёг на слайды',
                  'Вот предпросмотр слайдов одной из моих каруселей.',
                  fill='0% 0%'), 'Карусели: просмотр'),
    (story(photo('8405'), 'Хочешь посмотреть, как я это собрала?', [
        'Напиши <em>«СТУДИЯ»</em> в директ. Покажу, как у меня устроена сборка.',
    ]), 'Призыв'),
]
