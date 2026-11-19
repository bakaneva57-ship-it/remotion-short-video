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
PROOF = D / 'src' / 'fix-1119'

B.CSS += '''
.story-page.text-only { justify-content: center }
.story-page.text-only h2 { font-size: 78px }
.story-page.studio-screen { justify-content: center; gap: 34px }
.story-page.studio-screen .visual { flex: 0 1 auto; background: transparent;
 box-shadow: 0 0 0 2px #d9d3c6, 0 10px 30px rgba(60,40,30,.12) }
.story-page.studio-screen .visual img { width: 100%; height: auto; max-height: 760px }
.story-page.studio-screen.player { display: grid; grid-template-columns: 430px minmax(0, 1fr);
 align-items: center }
'''


def text_slide(title, copy):
    return story('', title, [copy]).replace('class="story-page"', 'class="story-page text-only"', 1)


def studio_slide(file, title, copy, *, player=False):
    page = story(screen(file), title, [copy])
    classes = 'story-page studio-screen player' if player else 'story-page studio-screen'
    return page.replace('class="story-page"', f'class="{classes}"', 1)


items = [
    (text_slide('А с кем из подписчиков тебе хочется <em>разговаривать</em>?',
                'Когда посты видит много людей, легко увлечься цифрой.'), 'Хук'),
    (text_slide('У моей знакомой было <em>100 000 подписчиков</em>',
                'У неё были красивые, сексуализированные фото. Она рассказывала, что люди подписывались только на такой контент, а на другой не приходили.'), 'Пример знакомой'),
    (text_slide('У моего аккаунта был охват <em>от 5 млн в месяц</em>',
                'Я тоже гналась за количеством. Но этот охват не давал мне реальных связей.'), 'Мой опыт'),
    (story(screen(D / 'src/IMG_9578.jpg'), 'А теперь представь <em>3 000 подписчиков</em>', [
        'Пусть среди них будет всего несколько человек, с которыми можно переписываться, делиться своим и со временем выстроить доверие.',
    ]), 'Поворот: доверенный круг'),
    (text_slide('А если мой пост поможет <em>одному человеку</em>?',
                'Сейчас перед постом мне интереснее думать, кому он может помочь попробовать то, что давно откладывал.'), 'Что поменялось'),
    (story(screen(D / 'src/IMG_1144.jpg'), 'Хочу, чтобы на это оставались силы', [
        'Когда весь вечер уходит на сборку, на следующий пост сил уже мало. Поэтому часть работы я отдала Студии.',
    ]), 'Зачем мне Студия'),
    (studio_slide(PROOF / 'studio-video.png', 'Смотрю черновик ролика',
                  'В Студии открываю первую сборку и смотрю, как получились монтаж и подписи.', player=True), 'Ролики: просмотр'),
    (studio_slide(PROOF / 'studio-edit.png', 'Оставляю правку на нужной секунде',
                  'Выбираю момент и говорю или пишу, что поменять. Правки можно отдать в работу одним заказом.'), 'Ролики: правка'),
    (studio_slide(PROOF / 'studio-questions.png', 'Карусель начинается с вопроса',
                  'Студия задаёт вопрос, а я отвечаю голосом. Рассказываю, как было, своими словами.'), 'Карусели: голосовой ответ'),
    (studio_slide(D / 'src' / 'carousels-detail.png', 'Смотрю, как рассказ лёг на слайды',
                  'Из ответа собираются слайды. Открываю их в Студии и пишу, что поправить в карусели.'), 'Карусели: слайды и правка'),
    (text_slide('Хочешь посмотреть, как я это собрала?',
                'Напиши <em>«СТУДИЯ»</em> в директ. Покажу, как у меня устроена работа с роликами и каруселями.'), 'Призыв'),
]
