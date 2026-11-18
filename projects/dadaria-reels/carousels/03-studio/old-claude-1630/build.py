#!/usr/bin/env python3
"""03, правка15:01: личная история, подтверждённые авторские кадры, светлые локальные подложки без общей тёмной вуали."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
B.CSS+='''
.bg03{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}
.card03{position:absolute;left:64px;width:952px;padding:29px 34px;border-radius:18px;background:#fffdf8;color:#192722;font-size:43px;line-height:1.28;font-weight:400}
.title03{font-family:Georgia,serif;font-style:italic;font-size:63px;line-height:1.1;font-weight:400;letter-spacing:-1px}
.rose03{background:#f7e8e2}.small03{font-size:35px;line-height:1.3}
.evidence03{position:absolute;left:64px;width:952px;margin:0;border-radius:16px;overflow:hidden;background:white}
.evidence03 img{display:block;width:100%;height:100%;object-fit:cover;object-position:left top}
'''
def photo(src,pos='50% 50%'):
 return f'<img class="bg03" src="{src}" style="object-position:{pos}">'
def card(value,top,kind='',size=43):
 return f'<div class="card03 {kind}" data-block style="top:{top}px;font-size:{size}px">{value}</div>'
def title(value,top=175):
 return f'<h1 class="card03 title03" data-block style="top:{top}px">{value}</h1>'
def shot(file,top,height):
 return f'<figure class="evidence03" data-block style="top:{top}px;height:{height}px"><img src="../src/{file}" alt="Настоящий готовый ролик в моей Студии"></figure>'
P=[
 photo('../assets/cover-sad-9485.png','50% 0%')+
 card('Я устала страдать<br>от человеческой<br>безответственности.',800,'title03 rose03',64)+
 card('Бизнес приносил 300–400 тысяч,<br>а потом всё посыпалось. Что я сделала.',1115,size=40),
 photo('../src2/0329.jpg','50% 45%')+
 title('У меня был свой интенсив')+
 card('Бизнес приносил 300–400 тысяч.<br>Надо было масштабироваться,<br>и я позвала друга в проект.',1000,size=43),
 photo('../src2/0324.jpg','50% 48%')+
 title('А потом всё посыпалось')+
 card('Клиенты писали с проблемами.<br>Команда не справлялась.<br><br>Партнёр мог просто не выйти на связь.<br>А потом ещё и кинул меня на деньги.',815,'rose03',42),
 photo('../assets/thought-own-source.jpg','50% 0%')+
 title('И снова искать человека?')+
 card('Мне было важно понимать,<br>что происходит с проектом.<br><br>А теперь ещё и передавать<br>всю работу кому-то с нуля.<br>После этой истории было сложно.',855,size=42),
 photo(F+'IMG_3880.jpg','50% 50%')+
 title('Часть задач отдала Claude')+
 card('Это ИИ-помощник.<br>План, первая версия ролика, правки.<br><br>Я объясняю, что хочу получить.<br>Потом смотрю и говорю,<br>что нужно переделать.',820,'rose03',42),
 photo(F+'IMG_9192.jpg','50% 55%')+
 title('Теперь я вижу результат')+
 shot('ready-card.png',400,450)+
 card('Открываю Студию и вижу свой ролик.<br>Если нужно, оставляю правку голосом.<br>Следующую версию снова смотрю сама.',1010,size=42),
 photo(F+'IMG_0654.jpg','50% 55%')+
 title('Начни с одной своей задачи')+
 card('«Вот что я делаю: [описать задачу].<br>Вот пример нужного результата.<br><br>Разбей работу на шаги.<br>Что из этого можно передать ИИ?<br>Если данных не хватает, спроси».',405,'rose03',42)+
 card('Первый результат обязательно проверь.<br>У меня тоже не всё выходит с первого раза.',1070,size=40),
 photo('../assets/final-own-source.jpg','50% 0%')+
 title('Хочешь разобрать свою задачу?')+
 card('Напиши мне «ХОЧУ» в директ.<br>Помогу понять, какую часть работы<br>можно передать ИИ.',860,'rose03',43)+
 card('Карусель сделала нейронка.<br>Я наговорила её голосом.',1110,'small03',35),
]
if __name__=='__main__':B.render(D,P)
