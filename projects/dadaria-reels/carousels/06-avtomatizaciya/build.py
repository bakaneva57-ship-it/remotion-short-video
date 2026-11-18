#!/usr/bin/env python3
"""06, правка 15:07: её история (шаблоны, баннерная слепота, монтаж, декрет, Blender), до/после, оффер СТУДИЯ. Фото только её, затемнение снизу кадра."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
S='../src/'
B.CSS+='''
.shd{position:absolute;inset:0;background:linear-gradient(#0000 38%,#000b 72%,#000e)}
.tb{font-size:42px;position:absolute;left:65px;right:65px;bottom:85px}
.tb h2{font-family:Georgia,"Times New Roman",serif;font-style:italic;font-weight:400;font-size:70px;line-height:1.08;letter-spacing:-1px;text-shadow:0 2px 12px rgba(0,0,0,.5);margin-bottom:22px}
.tb p{font-size:42px;line-height:1.24;font-weight:500;text-shadow:0 2px 10px rgba(0,0,0,.55)}
.tb p+p{margin-top:20px}
.tb b{font-weight:700}
.ph{object-fit:cover}
'''
def sl(photo,head,paras,pos='50% 30%'):
    return (f'<img class="ph" src="{S+photo}" style="object-position:{pos}"><div class="shd"></div>'
            f'<div class="tb" data-block><h2>{head}</h2>'+''.join(f'<p>{p}</p>' for p in paras)+'</div>')
P=[
 sl('IMG_0077.jpg','Одинаковый контент меня бесит',['Поэтому я собрала себе студию, где сама решаю, как всё выглядит.'],'50% 25%'),
 sl('IMG_9429.jpg','Автоматизация казалась стрёмной',['Я думала, что это шаблоны и повторение. Мне не хотелось делать, как все.'],'50% 25%'),
 sl('fr22.jpg','Хотелось пробивать баннерную слепоту',['С детства тянуло к уникальному. Когда видишь десять аккаунтов, будто их ведёт один автор, это раздражает.'],'50% 25%'),
 sl('IMG_9619.jpg','Моя боль была с монтажом',['Я люблю монтировать. Но контента нужно много, и форматы получаются не всегда. С монтажёрами тоже непросто: одна ушла в декрет, и пришлось искать выход.'],'50% 40%'),
 sl('IMG_0157.jpg','Обновились нейронки. Мне стало интересно',['Я поняла: сама по себе нейронка ничего не сделает. Нужен человек, который объясняет задачу и смотрит результат.'],'50% 40%'),
 ('<img class="ph" src="../src/before-0171.jpg" style="height:660px;object-position:50% 60%"><div class="shd" style="height:660px;background:linear-gradient(#0000 25%,#000e)"></div>'
  '<div class="tb" data-block style="bottom:auto;top:395px;font-size:40px"><h2 style="font-size:60px;margin-bottom:12px">До и после</h2><p><b>До:</b> монтирую руками или жду монтажёра.</p></div>'
  '<div style="position:absolute;left:0;right:0;top:660px;bottom:0;background:#0b0b0b"></div>'
  '<img src="../src/studio-montage.png" style="position:absolute;left:65px;top:700px;width:340px;height:560px;border-radius:18px;object-fit:cover;object-position:50% 0%">'
  '<div class="tb" data-block style="left:450px;right:65px;top:740px;bottom:auto"><p style="font-size:40px"><b>После:</b> я менеджер системы. Говорю, что хочу, Claude и нейронки собирают ролик в моей Студии, я смотрю и прошу переделать.</p></div>'),
 sl('fr6.jpg','Другого варианта я не вижу',['Даже моушен в Блендере теперь доступен без команды. Остаётся учиться с этим работать.'],'50% 45%'),
 sl('fr16.jpg','Хочешь такую же студию?',['Напиши в директ <b>«СТУДИЯ»</b>, расскажу, как собрать под твои задачи.','Эту карусель я наговорила голосом, дальше собрал ИИ.'],'50% 25%'),
]
if __name__=='__main__':B.render(D,P)
