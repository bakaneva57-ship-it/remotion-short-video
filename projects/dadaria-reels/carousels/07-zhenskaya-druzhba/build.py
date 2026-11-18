#!/usr/bin/env python3
"""Карусель из собственного Reel Dfz5Xv-Se-K: личная история о дружбе, без обобщений и научных вставок из caption."""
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
 B.hook(F+'IMG_7167.jpg',['Я считала себя пацанкой<br>и почему-то отвергала<br>женскую дружбу.','А потом одна встреча<br>заставила меня передумать.'],top=210),
 B.named(F+'IMG_2124.jpg','С парнями привычнее','Я всегда больше стремилась<br>к парням. Мужчины очень много<br>мне дали в жизни,<br>я их обожаю.',cap_top=945),
 B.named(F+'IMG_5104.jpg','Но не хватало понимания','Когда речь о чувствах,<br>отношениях и договорённостях,<br>мне стало не хватать понимания.',cap_top=990),
 B.named(F+'IMG_3379.jpg','А потом — один разговор','Пообщалась с девушкой<br>и поняла: вот оно.<br>Вот чего мне так хотелось<br>добиться от парней.',cap_top=945),
 B.named(F+'IMG_4547.jpg','Мне казалось, мы разные','Я думала: девочки — это<br>маникюрчики, миленькие штучки.<br>А у меня другие интересы.',cap_top=990),
 B.named(F+'IMG_2046.jpg','Оказалось, есть такие же','Мне интересны предпринимательство,<br>маркетинг, съёмки, крипта, бокс.<br>И есть девчонки,<br>которым интересно то же.',cap_top=945),
 B.hook(F+'IMG_9560.jpg',['Таких девушек<br>я и хочу найти.','Узнала себя?<br>Напиши мне, давай дружить.'],top=750),
]
if __name__=='__main__':B.render(D,P)
