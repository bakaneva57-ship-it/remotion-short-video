#!/usr/bin/env python3
"""04, правка15:03: её причина,9понятныхшагов, настоящийUGCреференс/результат, светлыефото безкислотнойзелени."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
A='../src/author1515/'
S='../src/evidence-1118/'
B.CSS+='''
@font-face{font-family:Anticva;src:url('../src/fonts/Anticva-Regular.otf') format('opentype');font-weight:400}
html,body{background:#FBF7F2;color:#20252B}
.back{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover;object-position:50% 38%}
.tint{position:absolute;inset:0;background:#ECD5D8}
.title04{position:absolute;left:65px;right:65px;font:400 62px/1.12 Anticva,Georgia,serif;letter-spacing:-.7px;padding:22px 30px;border-radius:18px;background:#FBF7F2;color:#20252B}
.body04{position:absolute;font-size:37px;line-height:1.3;font-weight:400;letter-spacing:-.2px;color:#20252B}
.panel04{position:absolute;background:#FBF7F2;color:#20252B;border-radius:18px;padding:27px 31px;font-size:37px;line-height:1.3}
.evb{position:absolute;margin:0;overflow:hidden;border-radius:18px;background:#fff}
.evb img{display:block;width:100%;height:100%;object-fit:cover}
.pic{position:absolute;margin:0;overflow:hidden;border-radius:18px;background:#eee}
.pic img{display:block;width:100%;height:100%;object-fit:cover}
.label04{position:absolute;font-size:34px;line-height:1.18;font-weight:500;color:#20252B}
.small04{position:absolute;font-size:34px;line-height:1.25;color:#20252B}
'''
def background(file,own=False,pos='50% 38%'):
 return f'<img class="back" src="{A+file if own else F+file}" style="object-position:{pos}">'
def title(n,t,top=170,size=62):
 return f'<h1 class="title04" data-block style="top:{top}px;font-size:{size}px">{(str(n-1)+'. ') if n>1 else ''}{t}</h1>'
def panel(t,x,y,w=950,size=37,color='#FBF7F2'):
 return f'<div class="panel04" data-block style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;background:{color}">{t}</div>'
def text(t,x,y,w=950,size=37):
 return f'<div class="body04" data-block style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{t}</div>'
def photo(file,x,y,w,h,own=True,pos='50% 40%'):
 return f'<figure class="pic" data-block style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{A+file if own else F+file}" style="object-position:{pos}"></figure>'
def screen(file,x,y,w,h,contain=False,pos='left top'):
 return f'<figure class="evb" data-block style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{S+file}" style="object-fit:{"contain" if contain else "cover"};object-position:{pos}"></figure>'
def label(t,x,y,w=430):
 return f'<div class="label04" data-block style="left:{x}px;top:{y}px;width:{w}px">{t}</div>'
P=[
 # 1. Её лицо остаётся видимым; текст защищён одной светлой карточкой, фото не затемнено.
 background('her-cover.jpg',True,'50% 38%')+
 title(1,'Я собрала монтажную<br>студию, не будучи<br>программистом',825,61)+
 panel('Покажу, почему я это сделала<br>и как теперь работаю с роликами.',65,1120,size=35),
 # 2. Личная причина прежде схемы.
 title(2,'Я люблю монтировать.<br>Но роликов нужно много',size=59)+
 photo('her-story.jpg',65,425,440,440,pos='50% 28%')+
 photo('IMG_4877.jpg',545,425,470,440,False)+
 panel('Хотелось пробовать новые форматы.<br>А время уходило на сам монтаж.<br><br>Я решила попробовать передать эту часть ИИ.',65,935,size=37,color='#ECD5D8'),
 # 3. Конкретное задание вместо абстрактного «нахожу тему».
 title(3,'Прошу Claude<br>найти удачные заходы',size=59)+
 screen('02-topics.png',65,395,950,425,pos='50% 12%')+
 panel('Прошу найти ролики в моей нише,<br>которые набрали больше обычного у автора.<br>К каждому нужны удачный заход<br>и тема, которую я могу раскрыть на своём опыте.',65,870,size=35),
 # 4. Её голосом формируется смысл, а не только комментарий после рендера.
 title(4,'Собираем сценарий',size=62)+
 photo('her-voice.jpg',65,355,430,670,pos='50% 30%')+
 panel('<b>Что делаю я</b><br>Выбираю тему и голосом объясняю, что хочу сказать.<br><br><b>Что делает Claude</b><br>Собирает из моих слов сценарий.',535,390,480,34,color='#ECD5D8')+
 text('Сначала согласуем мысль.<br>Потом я снимаю видео.',65,1120,size=39),
 # 5. Реальный образец и реальный её ролик, роли изображений подписаны.
 title(5,'Показываю пример монтажа',size=56)+
 label('Референс UGC',65,345)+label('Мой ролик',585,345)+
 photo('reference-ugc.jpg',65,405,430,690,pos='50% 32%')+
 photo('result-ugc.jpg',585,405,430,690,pos='50% 32%')+
 text('Беру подачу заголовка, подписей и вставок.<br>Справа мой ролик. Другие примеры есть в профиле.',65,1140,size=34),
 # 6. Сохраняем честное различение таймлайна и отчёта проверяющего.
 title(6,'Сначала проверяем',size=62)+
 photo('her-check.jpg',65,350,950,300,pos='50% 32%')+
 screen('04-check-details.png',65,690,950,235)+
 label('На экране таймлайн ролика',65,945,950)+
 panel('Проверяющий ищет технические ошибки.<br>Например, паузы и подписи за краем кадра.<br>Потом я сама смотрю, что получилось.',65,1030,size=35,color='#E8E4AD'),
 # 7. Светлое фото + карточки, без второго слоя общего затемнения.
title(7,'Говорю, что поменять',size=62)+
 screen('05-feedback.png',65,375,950,390,True)+
 panel('«Здесь грустная история.<br>Давай фото без улыбки».',65,805,size=44,color='#ECD5D8')+
 photo('IMG_4597.jpg',65,1000,400,270,False,pos='50% 55%')+
 panel('Пишу или говорю голосом.<br>Правка остаётся<br>под нужным роликом.',495,1000,w=520,size=34),
 # 8. Показан настоящий готовый файл и его описание.
 title(8,'Забираю готовый ролик',size=62)+
 screen('06-ready.png',65,380,950,470,True)+
 text('Когда всё устраивает, скачиваю файл.<br>Описание тоже здесь, можно скопировать.',65,890,size=38)+
 photo('IMG_0654.jpg',65,1040,303,220,False,'50% 45%')+photo('IMG_0014_work1515.jpg',388,1040,304,220,False,'50% 55%')+photo('IMG_9192.jpg',712,1040,303,220,False,'50% 50%'),
 # 9. Свободнее композиция, одна просьба написать и честная пометка про ИИ.
 title(9,'Хочешь собрать такую же?',size=60)+
 photo('her-final.jpg',65,390,430,680,pos='50% 35%')+
 panel('Напиши в директ<br>«СТУДИЯ» и задачу,<br>которую хочешь<br>передать ИИ.<br><br>Расскажу,<br>с чего начать.',545,460,470,38,color='#ECD5D8')+
 panel('Эту карусель я тоже наговорила голосом.<br>Собрала её с ИИ.',65,1115,size=34),
]
if __name__=='__main__':B.render(D,P)
