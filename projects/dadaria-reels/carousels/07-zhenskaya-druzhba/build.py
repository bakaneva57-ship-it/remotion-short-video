#!/usr/bin/env python3
"""07, правка 15:09: больше её на фото (кадры её видео и селфи), человеческая сторона, её голос. Затемнение снизу кадра."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
S='../src/'
B.CSS+='''
.shd{position:absolute;inset:0;background:linear-gradient(#0000 36%,#000b 70%,#000e)}
.tb{font-size:42px;position:absolute;left:65px;right:65px;bottom:85px}
.tb h2{font-family:Georgia,"Times New Roman",serif;font-style:italic;font-weight:400;font-size:70px;line-height:1.08;letter-spacing:-1px;text-shadow:0 2px 12px rgba(0,0,0,.5);margin-bottom:22px}
.tb p{font-size:42px;line-height:1.24;font-weight:500;text-shadow:0 2px 10px rgba(0,0,0,.55)}
.tb p+p{margin-top:20px}
.tb b{font-weight:700}
.ph{object-fit:cover}
'''
def sl(photo,head,paras,pos='50% 22%'):
    return (f'<img class="ph" src="{photo if photo.startswith('..') else S+photo}" style="object-position:{pos}"><div class="shd"></div>'
            f'<div class="tb" data-block><h2>{head}</h2>'+''.join(f'<p>{p}</p>' for p in paras)+'</div>')
P=[
 sl('../src3/IMG_9625.jpg','Я считала себя пацанкой',['И почему-то не дружила с девочками. Теперь думаю, зря.']),
 sl('p2.jpg','Меня всегда тянуло к парням',['Мужчины много мне дали в жизни, я их обожаю.']),
 sl('p3.jpg','Но мне не хватало понимания',['Когда речь о чувствах и договорённостях, люди часто сами не знают, чего хотят и куда идут.']),
 sl('../src3/IMG_9624.jpg','Потом я поговорила с девчонкой',['И поняла: вот это понимание я так хотела получить от парней.'],'50% 30%'),
 sl('../src3/IMG_0324.jpg','Я думала, девочки это маникюр',['А мне интересны бизнес, маркетинг, съёмки, крипта и бокс.'],'50% 40%'),
 sl('../src3/IMG_0295.jpg','Оказалось, есть такие же',['Их меньше, но они есть. И они понимают с полуслова.'],'50% 35%'),
 sl('p7.jpg','Если это про тебя',['Напиши мне в директ, давай дружить.','Эту карусель я наговорила голосом, дальше собрал ИИ.']),
]
if __name__=='__main__':B.render(D,P)
