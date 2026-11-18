#!/usr/bin/env python3
"""Карусель 08: авторский вопрос об аудитории — 100 тысяч на фигуру или 3 тысячи на тебя? Её голосовой ответ 18.11, карточка f-carousel-next-audience-1118."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
B.CSS+='''
.shade{background:linear-gradient(#000a,#0003 40%,#0003 60%,#000d)!important}
.hook{left:70px;right:70px;font-size:59px;line-height:1.12}
.name{top:180px;left:65px;right:65px;font-size:76px;line-height:1.12}
.cap{left:65px;right:65px;padding:0;font-size:46px;line-height:1.22}
'''
P=[
 B.hook(F+'IMG_6763.jpg',['100 тысяч на фигуру','или 3 тысячи — но на тебя?'],top=170),
 B.named(F+'IMG_0190.jpg','Все гонятся за цифрой','Просмотры, подписчики, охваты.<br>Кажется, чем больше — тем лучше.<br>Но важно: кто именно за этой цифрой?',cap_top=950),
 B.named(F+'DSC09838.jpg','100к на фигуру — и они молчат','Подписались ради тела, а ты говоришь<br>про бизнес. В нужный момент —<br>не купят, не придут, не напишут.',cap_top=950),
 B.named(F+'IMG_5784.jpg','Цифра висит, а движения нет','Ты считаешь себя крутым. Но если<br>не выходишь к людям и не общаешься —<br>эта цифра особо ничего не значит.',cap_top=950),
 B.named(F+'IMG_0235.jpg','Маленькая аудитория — другая история','3 тысячи человек, которые тебя знают<br>и доверяют — это ресурс. С ними<br>можно запустить продукт, получить отклик.',cap_top=950),
 B.hook(F+'IMG_7942.jpg',['Я думаю про своих 3 тысячи.','А ты ради кого ведёшь блог?<br>Напиши в комментариях.'],top=750),
]
if __name__=='__main__':B.render(D,P)
