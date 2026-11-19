#!/usr/bin/env python3
"""13: нейронка прочитала мой канал за год. Быстрая карусель: портреты + её фразы из канала."""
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
"""
G = D.parent.parent / 'media/photo-pool'
def p(n):
    return screen(G / n).replace('class="visual"', 'class="visual photo"')
S = [
 (p('../selfies-1118/jpg/IMG_9702.jpg'), 'Что будет, если дать нейронке прочитать <em>200 своих постов?</em>',
  ['Может ли она повторить мой тон речи?'], 'cover', 'Хук'),
 (p('../selfies-1118/jpg/IMG_9431.jpg'), 'Мне стало интересно.',
  ['Потому что у нас проблема с формулировками каруселей.',
   'Очень мало текста. Либо он сухой, шаблонный.'], 'top', 'Проблема'),
 (p('gallery-1119/IMG_0409.jpg'), 'Я загрузила ей, как я формирую мысли.',
  ['И она сделала первый пост. Очень хороший.',
   'И эта карусель тоже написана нами вместе. Я её никак не собирала, только голосом наговорила.'], 'top', 'Что сделала'),
 (p('IMG_7689.jpg'), 'А ещё мне стало интересно: что если сделать ревью себя?',
  ['Полностью, через голосовые и посты. Там часы голосовых, всё перевели в текст.',
   'Просто чтобы лучше понять себя.'], 'top', 'Ревью себя'),
 (p('../selfies-1118/jpg/IMG_9626.jpg'), 'И она нашла мои же слова.',
  ['«Самое ценное, что у меня всегда было: Бог и образы в голове, творчество.»',
   '«Не понимаю как остановиться. Просто быть, не достигая.»'], 'top', 'Что нашла'),
 (p('gallery-1119/IMG_0587.jpg'), 'Думаю упаковать это в продукт в Telegram.',
  ['Потому что у многих сейчас нет доступа к Claude в России.',
   'Было бы вам интересно сделать полный разбор себя? Пишите в комментарии.'], 'top', 'Призыв'),
]
if __name__ == '__main__':
    build(D, [(story(v, t, ps, order=o), step) for v, t, ps, o, step in S], __doc__)
