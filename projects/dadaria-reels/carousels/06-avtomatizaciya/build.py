#!/usr/bin/env python3
"""06, пересборка 19.11 по HEARD.md и шаблону структуры. Формулировки её голосового (source.json), без кадров из видео; автоматизация = ноутбук."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from heardlib import *
D=Path(__file__).resolve().parent
A='file://'+str(D.parent/'05-voprosy-dlya-pary/assets')+'/'
FEED='<div class="zone" style="background:#111"><div style="display:flex;gap:14px;padding:310px 30px 20px">'+''.join('<div style="width:78px;height:78px;border-radius:50%;background:linear-gradient(135deg,#f7b267,#c4527a);border:4px solid #111;outline:3px solid #c4527a"></div>' for _ in range(10))+'</div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;padding:0 6px">'+''.join('<div style="height:140px;background:linear-gradient(160deg,#ffe3bf,#ffb3c9);display:flex;align-items:center;justify-content:center;font:700 34px/1.2 Georgia,serif;color:#2a0f1f;text-align:center;padding:20px">5 советов<br>для роста</div>' for _ in range(9))+'</div></div>'
BA='<div class="zone"><div class="grid" style="grid-template-columns:1fr 1fr"><div style="position:relative;overflow:hidden"><img src="'+POOL+'IMG_4597.jpg" style="width:100%;height:100%;object-fit:cover;object-position:50% 88%"><div style="position:absolute;left:20px;bottom:24px;background:#ffe14d;color:#111;font:800 44px Georgia;padding:6px 20px;border-radius:10px">ДО</div></div><div style="position:relative;background:#16161d;padding:320px 24px 30px;font:600 30px/1.4 Helvetica,Arial,sans-serif"><div style="color:#d97757;margin-bottom:14px">Моя Студия</div><div style="background:#262633;border-radius:14px;padding:16px;margin-bottom:14px">Ролик 1<br><span style="color:#7be0a0">готов</span></div><div style="background:#262633;border-radius:14px;padding:16px;margin-bottom:14px">Ролик 2<br><span style="color:#ffe14d">жду твою правку</span></div><div style="background:#262633;border-radius:14px;padding:16px">Правка голосом</div><div style="position:absolute;left:20px;bottom:24px;background:#ffe14d;color:#111;font:800 44px Georgia;padding:6px 20px;border-radius:10px">ПОСЛЕ</div></div></div></div><div class="fade"></div>'
items=[
 (slide(ph('../selfies-1118/jpg/IMG_0078.jpg','50% 35%'),'Я всегда хейтила автоматизацию',['Казалось, что всё будет шаблонно, как у всех. Одинаковый контент меня бесит.']),'Хук'),
 (FEED+'<div class="fade"></div>'+text('Десять аккаунтов, будто их ведёт один автор',['Видишь такую ленту и листаешь дальше: глаз не за что зацепить. Это баннерная слепота.']),'Актуализация проблемы'),
 (slide(ph('IMG_6185.jpg','50% 40%'),'С детства тянуло к уникальному',['Мне хотелось пробивать баннерную слепоту, а не быть ещё одним одинаковым аккаунтом.']),'Ситуация: откуда это у меня'),
 (slide(ph('IMG_0014_work1515.jpg','50% 60%'),'Моя боль была с монтажом',['Я люблю монтировать. Но контента нужно много, а форматы получаются не всегда.']),'Что болело'),
 (slide(ph('IMG_0064.jpg','50% 40%'),'С монтажёрами тоже непросто',['Одна ушла в декрет, и пришлось искать выход. Снова искать человека, объяснять с нуля и ждать.']),'Почему прежний путь не подходит'),
 (slide(ph('../selfies-1118/jpg/IMG_0077.jpg','50% 35%'),'Обновились нейронки. Мне стало интересно',['Я зашла посмотреть, что они теперь умеют, и поняла: сама по себе нейронка ничего не сделает.'],logo=True),'Поворот: идея'),
 (slide(ph('IMG_7649.jpg','50% 40%'),'Нужен человек, который объясняет задачу',['Я объясняю, что хочу, смотрю результат и прошу переделать. Теперь я тот, кто управляет системой.']),'Почему нужен человек'),
 (slide(BA,'До и после',['<b>До:</b> монтирую руками или жду монтажёра.','<b>После:</b> я менеджер системы. Говорю, что хочу, а Claude и нейронки собирают ролик в моей Студии.'],logo=True),'До и после'),
 (slide(grid([('IMG_3880.jpg','50% 50%'),(A+'chatgpt-laptop-0157.jpg','50% 50%')]),'Как это выглядит у меня',['Объясняю задачу голосом, смотрю версию и говорю, что поправить.','Блендер раньше был только для тех, кто в нём умеет. Теперь я описываю, Claude собирает.']),'Как это выглядит'),
 (slide(ph('IMG_0651.jpg','50% 35%'),'Всё идёт к автоматизации',['Профессии рано или поздно уйдут. Менять нужно инструменты: монтажёр с автомонтажом даёт больший объём за те же деньги.','Как думаешь, куда мы идём?']),'Вывод'),
 (slide(ph('../selfies-1118/jpg/IMG_9624.jpg','50% 25%'),'Хочешь такую же студию?',['Напиши в директ «СТУДИЯ», расскажу, как собрать под твои задачи.','Эту карусель я наговорила голосом, дальше собрал ИИ.']),'Призыв к действию'),
]
if __name__=='__main__':build(D,items,__doc__)
