#!/usr/bin/env python3
"""04: реальный рабочий процесс, конкретные примеры задачи и правки, читаемые вставки, заголовки от y=170."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
S='../src/evidence-1118/'
B.CSS+='''
.bg{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}
.veil{position:absolute;inset:0;background:linear-gradient(#000b,#000a 55%,#000d)}
.role{position:absolute;left:64px;right:64px;top:170px;font:italic 70px/1.12 Georgia,serif;letter-spacing:-1px;color:#fff;text-shadow:0 2px 20px #0008}
.copy{position:absolute;color:#fff;line-height:1.28;font-weight:400;letter-spacing:-.3px;text-shadow:0 2px 15px #0008}
.head{font-weight:600;line-height:1.12;letter-spacing:-1px}
.evidence{position:absolute;margin:0;border-radius:16px;overflow:hidden;background:#fff;border:1px solid #fff9;box-shadow:0 16px 44px #0006}
.evidence img{display:block;width:100%;height:100%;object-fit:contain}
.paper{position:absolute;border-radius:16px;background:rgba(250,251,253,.97);color:#17212b;padding:28px 32px;line-height:1.3;font-size:38px;box-shadow:0 10px 40px #0003}
'''
def bg(file,body):return f'<img class="bg" src="{F+file}"><div class="veil"></div>'+body
def role(value):return f'<h1 class="role">{value}</h1>'
def text(value,x,y,w=952,size=38,head=False):return f'<div class="copy {"head" if head else ""}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{value}</div>'
def shot(file,x,y,w,h,zoom=False):return f'<figure class="evidence" data-source="{file}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{S+file}" alt="Настоящий экран Студии" style="{ "object-fit:cover;object-position:left top" if zoom else ""}"></figure>'
def paper(value,x,y,w=952,size=38):return f'<div class="paper" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{value}</div>'
P=[
 bg('IMG_3749.jpg',role('Моя Студия')+
    text('Мне важно открыть проект<br>и понять, что с ним.',64,285,size=56,head=True)+
    text('За месяц я собрала себе Студию.<br>Покажу, как здесь работаю над роликом.',64,450)+
    shot('01-overview.png',64,620,952,450)+
    paper('Идеи, версии и правки — всё рядом.<br>Можно открыть и посмотреть результат.',64,1120,size=36)),
 bg('IMG_0965.jpg',role('Выбираю, что снять')+
    text('В «Рецепте дня» смотрю примеры<br>и темы для роликов.',64,300,size=43)+
    shot('02-topics.png',104,465,872,570,True)+
    paper('Выбираю тему, про которую<br>мне самой есть что рассказать.<br>Потом снимаю свой исходник.',64,1070,size=37)),
 bg('IMG_4877.jpg',role('Объясняю, что хочу')+
    paper('Загружаю видео<br>и пример монтажа.<br><br>Говорю, что хочу<br>взять из примера:<br>шрифт, темп,<br>оформление вставок.',64,330,470,38)+
    shot('03-montage.png',574,320,442,790)+
    text('После этого открываю первую версию.<br>И смотрю, что получилось.',64,1170,size=38)),
 bg('IMG_2416.jpg',role('Сначала проверка')+
    text('До меня ролик проходит автопроверку.<br>Она ищет технические ошибки:',64,305,size=40)+
    paper('Например, длинную паузу<br>или подпись, которая вышла<br>за край кадра.',64,480,size=42)+
    shot('04-check-details.png',64,755,952,270,True)+
    text('На экране — таймлайн ролика.<br>После проверки я смотрю результат<br>и говорю, что ещё нужно поправить.',64,1090,size=37)),
 bg('IMG_7756.jpg',role('Говорю, что поменять')+
    text('Оставляю правку рядом с роликом.<br>Можно написать или сказать голосом.',64,305,size=40)+
    shot('05-feedback.png',64,495,952,380)+
    paper('«Здесь грустная история.<br>Давай фото без улыбки».',64,940,size=44)+
    text('Сразу понятно, какой кадр нужен.',64,1180,size=38)),
 bg('IMG_8980.jpg',role('Забираю результат')+
    text('Когда всё устраивает, скачиваю ролик.<br>Описание тоже здесь: можно скопировать.',64,305,size=40)+
    shot('06-ready.png',64,500,952,500)+
    paper('Если нужно ещё что-то поменять,<br>возвращаюсь к правкам.',64,1110,size=39)),
 bg('IMG_9692.jpg',role('Попробуй со своей задачей')+
    paper('У меня есть разговорное видео<br>и пример монтажа.<br><br>Хочу короткий ролик для Instagram.<br>Сначала предложи, что сократить<br>и какие вставки добавить.<br>Покажи план до монтажа.',64,335,size=39)+
    shot('07-start.png',64,840,952,170,True)+
    text('Хочешь разобраться, как собрать<br>такой процесс под себя?<br>Напиши мне.',64,1100,size=41)),
]
if __name__=='__main__':B.render(D,P)
