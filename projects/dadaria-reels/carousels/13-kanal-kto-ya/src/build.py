#!/usr/bin/env python3
"""13: нейронка прочитала мой канал за год. v3 20.11: каркас 10 «история» (research/2026-11-20-карусели-как-делают-другие.md),
её слова из поста tg-002 и правки ev-20261120-014308-ef15 («минимум 10 слайдов… предпоследние ни о чём… менять расположение»).
Фото — только её ✓ (knowledge/photo-pick.json)."""
import sys
from pathlib import Path
D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))
from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story
palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
B.CSS += """
.story-page .visual{flex:1 1 0;min-height:0;overflow:hidden}
.story-page .visual.photo img{object-fit:cover;object-position:center 30%}
.story-page.bg .tb{max-width:860px;margin:auto 0 0;background:#fff6f4;padding:30px 40px;border-radius:24px;z-index:1}
.story-page.bg .visual{position:absolute;inset:0;width:100%;height:100%;border-radius:0}
.story-page.bg .visual img{object-fit:cover;object-position:center 30%}
"""
G = D.parent.parent / 'media/photo-pool'
def p(n):
    return screen(G / n).replace('class="visual"', 'class="visual photo"')
def bg(slide):
    return slide.replace('class="story-page"', 'class="story-page bg"', 1)
S = [
 (p('gallery-1119/IMG_1797.jpg'), 'Дала нейронке прочитать <em>весь свой канал.</em> Она меня разобрала',
  [], 'cover', 'Хук'),
 (p('gallery-1119/IMG_9118.jpg'), 'У меня теперь так работает голова',
  ['Приходит мысль что-то создать, и я сразу проговариваю её Claude голосом.',
   'И меня это прям будоражит. Бывает, сижу в кафешке 6 часов подряд.'], 'bottom', 'Где я'),
 (p('gallery-1119/IMG_5548.jpg'), 'Началось с проблемы: карусели',
  ['Текст выходил сухой, шаблонный. Как будто не я писала.',
   'А я хочу, чтобы было моим голосом.'], 'top', 'Что болело'),
 (p('gallery-1119/IMG_2487.jpg'), 'Ну окей, а если дать ей всё?',
  ['Всё, как я формирую мысли. Не пару примеров, а прям всё.'], 'bg', 'Поворот'),
 (p('gallery-1119/IMG_3757.jpg'), 'Что я сделала',
  ['1) Выгрузила свой канал: 209 постов с января. Все мои «ппц», ночные отчёты, провалы, Бали, бывший партнёр.',
   '2) Плюс часы голосовых, которые мы перевели в текст. Их реально очень много, я много говорю.',
   '3) Попросила написать пост моим голосом.'], 'top', 'Как сделала'),
 (p('gallery-1119/IMG_1310.jpg'), 'А дальше стало интересно уже не про посты',
  ['А что если сделать ревью себя? Полноценный разбор личности по тому, что ты сам о себе говоришь.'], 'bottom', 'Неожиданное'),
 (p('gallery-1119/IMG_9176.jpg'), 'Она нашла мои же слова, которые я давно забыла',
  ['«Самое ценное, что у меня всегда было: Бог и образы в голове, творчество». Это февраль.'], 'bg', 'Доказательство'),
 (p('gallery-1119/1A27DAE2-8B1E-48B8-AF41-64ED815D526A.jpg'), '«Не понимаю, как остановиться. Просто быть, не достигая»',
  ['Это январь. Ахах, ничего не поменялось.',
   'Честно, было странно и приятно одновременно. Как будто кто-то очень внимательно слушал меня целый год.'], 'top', 'Что стало'),
 (p('gallery-1119/c0f588333d16e92d7c2812376bcfcf59.jpg'), 'Я была в шоке, что она может сказать',
  ['Об этом напишу следующий пост: что именно она про меня поняла.',
   'Хочу упаковать это в продукт в Telegram. У многих в России сейчас нет доступа к Claude.'], 'bottom', 'Дальше'),
 (p('IMG_2479.jpg'), 'Было бы вам интересно сделать <em>полный разбор себя?</em>',
  ['Пишите в комментарии. И подписывайтесь, чтобы узнать, как ещё нейронки могут автоматизировать жизнь.',
   'P.S. Эту карусель я не писала руками. Только наговорила.'], 'top', 'Призыв'),
]
if __name__ == '__main__':
    out = []
    for v, t, ps, o, step in S:
        sl = story(v, t, ps, order='top' if o == 'bg' else o)
        out.append((bg(sl) if o == 'bg' else sl, step))
    build(D, out, __doc__)
