#!/usr/bin/env python3
"""08 «Аудитория»: личный опыт, доверие и работа в Студии."""

import sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))
from heardlib import B, M, build
from approved_layout import palette, screen
from story_layout import story

palette('#f8f5f0', '#ece8df', '#954230', '#ffbca8')
B.CSS += """
.story-page:not(:has(.visual)){justify-content:center;padding-bottom:180px}
.story-page .visual.photo img {object-fit:cover;object-position:center 44%}
.story-page .visual.studio-screen{display:grid;place-items:center;background:transparent}
.story-page .visual.studio-screen img{min-height:0;max-height:100%;object-fit:contain}
.story-page.portrait-background .tb {max-width:820px;margin:auto 0 0;
 background:#fffaf1;padding:34px 42px;border-radius:24px;z-index:1}
.story-page.portrait-background .visual {position:absolute;inset:0;width:100%;height:100%;border-radius:0}
.story-page.portrait-background .visual img {object-fit:cover;object-position:center 37%}
"""


def photo(name):
    return screen((M / 'photo-pool' / name).resolve()).replace('class="visual"', 'class="visual photo"')


def studio_slide(file, title, copy):
    visual = screen(D / 'src' / file).replace('class="visual"', 'class="visual studio-screen"')
    return story(visual, title, [copy])


items = [
    (story(photo('../selfies-1118/jpg/IMG_9431.jpg'), '<em>От 5 млн охвата в месяц.</em> А с кем я сблизилась?', [
        'Я смотрела на цифру. Но она не отвечала на этот вопрос.',
    ], order='cover'), 'Хук'),
    (story('',
           'У знакомой было <em>100 000 подписчиков</em>', [
        'Они приходили на красивые, сексуализированные фото. Она рассказывала, что на другой контент эти люди уже не приходили.',
    ]), 'Пример знакомой'),
    (story(photo('IMG_7689.jpg'), 'У меня была своя гонка за охватом', [
        'Посты видело много людей. Но реальных связей у меня от этого не появлялось.',
    ]), 'Мой опыт'),
    (story('', 'А теперь представь <em>3 000 подписчиков</em>', [
        'Пусть среди них всего несколько человек, с которыми можно переписываться, делиться своим и выстраивать доверие.',
    ]), 'Поворот'),
    (story(photo('../selfies-1118/jpg/IMG_9702.jpg'), 'С кем я хочу разговаривать?', [
        'Вот о чём мне интереснее подумать перед постом.',
    ]).replace('class="story-page"', 'class="story-page portrait-background"', 1), 'Кому я пишу'),
    (story('', 'Если ты изменишь жизнь одного человека', [
        'Это будет лучше, чем сто человек, которые просто ради похоти смотрят.',
    ]), 'Что важнее охвата'),
    (studio_slide('studio-timeline-round3.jpg', 'Правку привязываю к нужной секунде',
                  'Часть сборки отдаю Студии. На таймлайне видно, в каком месте ролика я нахожусь.'), 'Ролики: таймлайн'),
    (studio_slide('studio-question-field.jpg', 'А для карусели рассказываю голосом',
                  'Сначала рассказываю, как было.'), 'Карусели: история голосом'),
    (studio_slide('studio-carousel-preview-round3.jpg', 'Потом смотрю, как рассказ лёг на слайды',
                  'Вот предпросмотр слайдов одной из моих каруселей.'), 'Карусели: просмотр'),
    (story('', 'Хочешь посмотреть, как я это собрала?', [
        'Напиши <em>«СТУДИЯ»</em> в директ. Покажу, как у меня устроена сборка.',
    ]), 'Призыв'),
]
