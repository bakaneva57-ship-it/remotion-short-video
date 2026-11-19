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
G = D.parent.parent / 'media/photo-pool/gallery-1119'
def p(n):
    return screen(G / n).replace('class="visual"', 'class="visual photo"')
S = [
 (p('IMG_0587.jpg'), 'Я дала нейронке прочитать <em>свой канал за год.</em>', ['209 постов. И спросила: кто я?'], 'cover', 'Хук'),
 (p('IMG_0409.jpg'), 'Она сказала: исследователь и творец.', ['И нашла мои же слова: «Самое ценное, что у меня всегда было: Бог и образы в голове, творчество.»'], 'top', 'Ответ'),
 (p('IMG_0185.jpg'), 'Я правда учусь быстро.', ['14 января купила Midjourney. 27 января сделала первый платный заказ.'], 'top', 'Сильное'),
 (p('IMG_0285.jpg'), 'Но не умею остановиться.', ['«Не понимаю как остановиться. Просто быть, не достигая.» А через 10 месяцев: «Зачем докручивать одно? Давай все попробуем.»'], 'top', 'Тень'),
 (p('IMG_0405.jpg'), 'В целом, да. Прикольно.', ['Действительно интересно узнавать себя.'], 'top', 'Поворот'),
 (p('IMG_0096.jpg'), 'Хочешь так же про себя?', ['Пиши, разберёмся.'], 'top', 'Призыв'),
]
if __name__ == '__main__':
    build(D, [(story(v, t, ps, order=o), step) for v, t, ps, o, step in S], __doc__)
