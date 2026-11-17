#!/usr/bin/env python3
"""Информативная карусель 04: семь шагов, настоящие экраны Студии, затемнённые фото; правка 18.11 01:57."""
import sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
S='../src/evidence-1118/'
B.CSS+='''
.bg{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}
.veil{position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.72),rgba(0,0,0,.59) 55%,rgba(0,0,0,.82))}
.role{position:absolute;left:64px;right:64px;top:58px;font:italic 84px/1.12 Georgia,serif;letter-spacing:-1px;color:#fff;text-shadow:0 2px 20px #0008}
.copy{position:absolute;color:#fff;line-height:1.28;font-weight:400;letter-spacing:-.3px;text-shadow:0 2px 15px #0008}
.head{font-weight:600;line-height:1.12;letter-spacing:-1.1px}
.evidence{position:absolute;margin:0;border-radius:16px;overflow:hidden;background:#fff;border:1px solid #fff9;box-shadow:0 16px 44px #0006}
.evidence img{display:block;width:100%;height:100%;object-fit:contain}
.paper{position:absolute;border-radius:16px;background:rgba(250,251,253,.96);color:#17212b;padding:30px 34px;line-height:1.33;font-size:36px;box-shadow:0 10px 40px #0003}
.step{display:flex;gap:22px;align-items:baseline;margin-bottom:28px}.step:last-child{margin-bottom:0}.step b{font:italic 48px Georgia,serif;color:#34566c;flex:none}
'''
def bg(file,body):return f'<img class="bg" src="{F+file}"><div class="veil"></div>'+body
def role(text):return f'<h1 class="role">{text}</h1>'
def text(value,x,y,w=952,size=36,head=False):return f'<div class="copy {"head" if head else ""}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{value}</div>'
def shot(file,x,y,w,h,dark=False):return f'<figure class="evidence" data-source="{file}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{ "background:#111" if dark else ""}"><img src="{S+file}" alt="Настоящий экран Студии"></figure>'
def paper(value,x,y,w=952,size=36):return f'<div class="paper" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{value}</div>'
check=json.loads((D/'src/evidence-1118/checker-source.json').read_text())
assert check['judges']['checker']==95 and check['judges']['version']=='черновик 2', 'Обновить подпись оценки по фактическому источнику'
P=[
 bg('IMG_3749.jpg',role('Моя Студия')+
    text('За месяц я собрала себе<br>контент-студию с ИИ.',64,180,size=56,head=True)+
    text('Вот как я теперь работаю<br>с идеями, роликами и правками.',64,335,size=37)+
    shot('01-overview.png',64,505,952,545)+
    paper('Открываю одно место и вижу,<br>что готово, а что ещё на правках.',64,1115)),
 bg('IMG_0965.jpg',role('Продюсер')+
    text('Когда не знаю, что снять',64,184,size=54,head=True)+
    text('Открываю «Рецепт дня» и выбираю тему.',64,306,size=36)+
    shot('02-topics.png',104,410,872,795)+
    text('Потом снимаю видео на своём примере.',64,1245,size=35)),
 bg('IMG_4877.jpg',role('Монтажёр')+
    text('Загружаю свои видео',64,184,size=56,head=True)+
    paper('<div class="step"><b>1</b><span>Передаю<br>исходник<br>и референс.</span></div><div class="step"><b>2</b><span>Объясняю,<br>какой хочу<br>результат.</span></div><div class="step"><b>3</b><span>Открываю<br>первую версию<br>ролика.</span></div>',64,370,390,35)+
    shot('03-montage.png',504,330,512,916,True)+
    text('Дальше проверяем файл.',64,1225,410,31)),
 bg('IMG_2416.jpg',role('Проверяющий')+
    text('Проверяет то, что легко пропустить',64,184,size=51,head=True)+
    paper('<div style="font:112px Georgia,serif;line-height:1">95<span style="font-size:40px">/100</span></div><div style="font-size:29px;margin-top:20px">Пример оценки:<br>черновик 2</div>',64,360,360,34)+
    text('Автопроверка отмечает<br>проблемы в кадре,<br>подписях и паузах.',470,375,545,38)+
    shot('04-review.png',64,710,952,190)+
    paper('Если проверка находит ошибку,<br>возвращаем ролик на правки.<br>Потом я сама смотрю результат.',64,990,size=37)+
    text('В примере: «Случайно оказалась в Дананге».',64,1265,size=27)),
 bg('IMG_7756.jpg',role('Мои правки')+
    text('Пишу, что нужно поменять',64,184,size=54,head=True)+
    text('Открываю ролик и оставляю правку.<br>Она хранится рядом с его версиями.',64,310,size=37)+
    shot('05-feedback.png',64,500,952,240)+
    paper('Например:<br><span style="font-size:42px">«Здесь грустная история.<br>Давай фото без улыбки».</span>',64,825,size=32)+
    text('Тему, стиль и финальное «да»<br>выбираю я.',64,1180,size=37)),
 bg('IMG_8980.jpg',role('Готовые')+
    text('Забираю файл и описание',64,184,size=54,head=True)+
    text('Когда всё устраивает,<br>скачиваю чистовой ролик.',64,310,size=38)+
    shot('06-ready.png',64,510,952,490)+
    paper('Описание можно скопировать тут же.<br>Дату выхода тоже отмечаю здесь.',64,1100,size=36)),
 bg('IMG_9692.jpg',role('С чего начать')+
    text('Возьми одну свою задачу',64,184,size=54,head=True)+
    paper('Я каждый день делаю [задачу].<br><br>У меня есть [файлы или данные].<br>Хочу получать [готовый результат].<br><br>Помоги собрать первый рабочий вариант.<br>Если чего-то не хватает, спроси.',64,330,size=36)+
    shot('07-start.png',64,835,952,155)+
    paper('Хочешь разобрать такую задачу вместе?<br><b>Напиши мне.</b>',64,1100,size=38)),
]
if __name__=='__main__':B.render(D,P)
