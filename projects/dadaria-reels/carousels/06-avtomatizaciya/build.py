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
 sl('IMG_0171.jpg','Моя боль была с монтажом',['Я люблю монтировать. Но контента нужно много, и форматы получаются не всегда. С монтажёрами тоже непросто: одна ушла в декрет, и пришлось искать выход.'],'50% 40%'),
 sl('IMG_0157.jpg','Обновились нейронки. Мне стало интересно',['Я поняла: сама по себе нейронка ничего не сделает. Нужен человек, который объясняет задачу и смотрит результат.'],'50% 40%'),
 sl('IMG_9619.jpg','До и после',['<b>До:</b> монтирую руками или жду монтажёра.','<b>После:</b> я менеджер системы. Говорю, что хочу, Claude и нейронки собирают, я проверяю и прошу переделать.'],'50% 25%'),
 sl('fr6.jpg','Другого варианта я не вижу',['Даже моушен в Блендере теперь доступен без команды. Остаётся учиться с этим работать.'],'50% 45%'),
 sl('fr16.jpg','Хочешь такую же студию?',['Напиши в директ <b>«СТУДИЯ»</b>, расскажу, как собрать под твои задачи.','Эту карусель я наговорила голосом, дальше собрал ИИ.'],'50% 25%'),
]
if __name__=='__main__':B.render(D,P)
