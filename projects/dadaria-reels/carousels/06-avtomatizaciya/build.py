#!/usr/bin/env python3
"""Карусель из собственного Reel Dfzz7twy4_3: её перемена отношения к автоматизации, без цифр из caption."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
B.CSS+='''
.shade{background:linear-gradient(#000a,#0003 40%,#0003 60%,#000d)!important}
.hook{left:70px;right:70px;font-size:60px;line-height:1.12}
.name{top:180px;left:65px;right:65px;font-size:76px;line-height:1.12}
.cap{left:65px;right:65px;padding:0;font-size:46px;line-height:1.22}
'''
P=[
 B.hook(F+'IMG_4597.jpg',['Я всегда хейтила<br>автоматизацию.','А теперь сама<br>ей пользуюсь.'],top=210),
 B.named(F+'IMG_3365.jpg','Казалось, всё шаблонно','Она казалась мне шаблонной,<br>странной. Я думала,<br>результат будет стрёмный.',cap_top=990),
 B.named(F+'IMG_3735.jpg','Передать свой навык','Если я могу научить человека<br>своей работе, можно попробовать<br>объяснить её и ИИ.',cap_top=990),
 B.named(F+'IMG_9741.jpg','Я пробую на монтаже','Монтаж я уже делаю<br>с помощью ИИ. Потом смотрю,<br>что получилось и что поправить.',cap_top=990),
 B.named(F+'IMG_1416.jpg','Всё равно нужен человек','Кто-то всё равно должен<br>координировать процессы<br>и смотреть, что получилось.',cap_top=990),
 B.named(F+'IMG_9517.jpg','Менять инструменты','Для себя я вижу один вариант:<br>учиться работать с ними<br>и передавать им часть работы.',cap_top=990),
 B.hook(F+'IMG_2505.jpg',['А что ты думаешь<br>про будущее нейросетей?','Чему сейчас стоит учиться?<br>Поделись в комментариях.'],top=750),
]
if __name__=='__main__':B.render(D,P)
