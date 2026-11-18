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
.evidence03 img{display:block;width:100%;height:100%;object-fit:cover;object-position:center}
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
 photo('../src/hook-0079.jpg','50% 30%')+
 card('Я устала страдать<br>от человеческой<br>безответственности.',830,'title03 rose03',58)+
 card('Расскажу, как часть команды мне заменил Claude.',1110,size=41),
 photo('../src2/0329.jpg','50% 45%')+
 title('У меня был свой интенсив')+
 card('Бизнес приносил 300–400 тысяч.<br>В первый месяц пришло 80 человек,<br>одна я не справлялась с заявками<br>и попросила друга помочь с операционкой.',780,size=40),
 photo('../src3/IMG_7851.jpg','50% 60%').replace('<img','<img data-zoom',1).replace('style="','style="transform:scale(1.75);transform-origin:76% 70%;',1)+
 title('А потом всё посыпалось')+
 card('Первые пару месяцев было хорошо.<br>Потом оказалось, что мы не готовы к масштабированию: система не выдержала.<br><br>Клиенты писали с проблемами.<br>Партнёр пропадал, а потом кинул меня на деньги.',340,'rose03',40),
 photo('../src3/IMG_9485-sharp.jpg','50% 25%')+
 title('И снова искать человека?')+
 card('Всё лето я грустила.<br>Играла в плойку, восстанавливалась<br>с ребятами. Мне было очень тяжело.<br><br>Начинать с нуля с новым человеком<br>я просто не могла.',855,size=42),
 photo('../src3/IMG_6288_work1118.jpg','50% 40%')+
 title('Часть задач отдала Claude')+
 card('Я погрузилась в Claude и поняла,<br>насколько это круто: человека<br>можно им заменить.<br><br>1. Говорю голосом, что хочу получить.<br>2. Claude собирает план и первую версию.<br>3. Смотрю и говорю, что переделать.',800,'rose03',40),
 photo(F+'IMG_9192.jpg','50% 55%')+
 title('Теперь я вижу результат')+
 shot('ready-card-crop.png',400,414)+
 card('Открываю Студию и вижу свой ролик.<br>Если нужно, оставляю правку голосом.<br>Следующую версию снова смотрю сама.',860,size=42),
 photo('../src3/IMG_0014.jpg','50% 50%')+
 title('Начни с одной своей задачи')+
 card('«Вот что я делаю: [описать задачу].<br>Вот пример нужного результата.<br><br>Разбей работу на шаги.<br>Что из этого можно передать ИИ?<br>Если данных не хватает, спроси».<br><br><b>Первый результат проверь сама.</b><br>У меня тоже не всё выходит с первого раза.',350,'rose03',42),
 photo('../src3/IMG_0294.jpg','50% 30%').replace('<img','<img data-blur',1).replace('style="','style="filter:blur(28px) brightness(1.05);transform:scale(1.15);',1)+
 f'<figure class="evidence03" data-block style="top:395px;left:160px;width:760px;height:460px"><img src="../src3/IMG_0294.jpg" style="object-position:50% 62%" alt="Фото"></figure>'+
 title('Хочешь разобрать свою задачу?')+
 card('Напиши мне «СТУДИЯ» в директ.<br>Помогу понять, какую часть работы<br>можно передать ИИ.',880,'rose03',43)+
 card('Карусель сделала нейронка.<br>Я наговорила её голосом.',1110,'small03',35),
]
if __name__=='__main__':B.render(D,P)
