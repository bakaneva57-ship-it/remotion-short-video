#!/usr/bin/env python3
"""08: выбор аудитории и наглядный путь работы в Студии."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
from heardlib import B, build, ph
from approved_layout import palette, screen
from story_layout import story

palette('#f8f5f0', '#ece8df', '#954230', '#ffbca8')
EVIDENCE = D.parent / '04-zavod/src/evidence-1118'
PROOF = D / 'src/fix-1119'
AUTHOR = D.parent / '04-zavod/src/author1515'
B.CSS += '''
.story-page .visual { background: transparent; border-radius: 0 }
.story-page.studio-screen { justify-content: center; gap: 34px }
.story-page.studio-screen .visual { flex: 0 1 auto; border-radius: 22px;
 box-shadow: 0 0 0 2px #d9d3c6, 0 10px 30px rgba(60,40,30,.12) }
.story-page.studio-screen .visual img { width: 100%; height: auto; max-height: 820px }
.story-page.studio-screen.player { display: grid; grid-template-columns: 430px 1fr;
 align-items: center; padding-top: 120px }
.story-page.studio-screen.player .visual img { max-height: 960px }
.studio-portrait img { filter: blur(18px); transform: scale(1.08) }
'''

def studio_slide(file, title, copy, *, order='top', player=False):
    page = story(screen(file), title, [copy], order=order)
    classes = 'story-page bottom' if order == 'bottom' else 'story-page'
    return page.replace(f'class="{classes}"',
                        f'class="{classes} studio-screen{" player" if player else ""}"', 1)



def blurred_portrait():
    return ph('../selfies-1118/jpg/IMG_0295.jpg', '50% 36%').replace('class="zone"', 'class="zone studio-portrait"', 1)


items = [
    (story(ph('../selfies-1118/jpg/IMG_9619.jpg', '50% 43%'),
           'Что мне дадут <em>100 000 подписчиков</em>?',
           ['Я тоже гналась за цифрой. Потом задумалась, кто за ней стоит.'], order='cover'), 'Хук'),
    (story(ph('IMG_0353.jpg', '50% 50%'),
           'У моей знакомой было <em>100 000 подписчиков</em>',
           ['Она рассказывала, что люди подписывались на сексуализированные фото. Когда она выкладывала что-то другое, новых подписчиков не прибавлялось.'], order='bottom'), 'Пример знакомой'),
    (story(ph((AUTHOR / 'her-cover.jpg').as_uri(), '50% 32%'),
           'Я тоже гналась за количеством',
           ['У моего аккаунта был охват <em>5 млн за месяц</em>. Я смотрела на эту цифру, а близкого общения с людьми от этого больше не становилось.'], order='top'), 'Мой опыт'),
    (story(ph('IMG_0325_night1118.jpg', '50% 56%'),
           'А теперь представь <em>3 000 подписчиков</em>',
           ['И среди них есть несколько человек, с кем тебе хочется говорить. Они отвечают, рассказывают про себя, и со временем вы уже знаете друг друга.'], order='bottom'), 'Другая аудитория'),
    (story(blurred_portrait(),
           'А если это поможет <em>одному человеку</em>?',
           ['Мне хочется, чтобы кто-то после моего поста решился попробовать то, что давно откладывал. Ради такого разговора мне и хочется вести блог.'], order='top'), 'Что важно мне'),
    (story(ph('IMG_3749.jpg', '50% 62%'),
           'Чтобы этот разговор продолжался',
           ['Если я весь вечер собираю один ролик, завтра я уже вряд ли сяду делать следующий. Поэтому часть работы я перенесла в Студию.'], order='bottom'), 'Зачем мне Студия'),
    (studio_slide(PROOF / 'studio-video.png',
                  'Сначала смотрю, что получилось',
                  'Из снятых клипов собирается черновик. Открываю его в Студии, смотрю ролик и подписи и решаю, что поменять.', player=True), 'Ролики: просмотр'),
    (studio_slide(PROOF / 'studio-edit.png',
                  'Правлю конкретный момент',
                  'Выбираю секунду, наговариваю или пишу, что поменять. Правки копятся и уходят в работу одним заказом.'), 'Ролики: правка'),
    (studio_slide(PROOF / 'studio-questions.png',
                  'Так же собираю карусели',
                  'Студия задаёт вопросы, я отвечаю голосом. Из ответа собирается карусель, и я говорю, что поправить.', order='bottom'), 'Карусели: идея и правки'),
    (studio_slide(EVIDENCE / '06-ready.png',
                  'Когда всё сошлось, забираю файлы',
                  'У ролика это чистовик и подпись. У карусели скачиваю все слайды одним архивом.'), 'Готовый материал'),
    (story(ph('IMG_4414.jpg', '50% 34%'),
           'Хочешь посмотреть, как я это собрала?',
           ['Напиши <em>«СТУДИЯ»</em> в директ. Покажу, как у меня устроена работа и с роликами, и с каруселями.'], order='top'), 'Призыв'),
]

if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
