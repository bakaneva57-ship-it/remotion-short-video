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
def tp(photo,head,paras,pos='50% 22%'):
    """текст сверху: когда человек внизу кадра"""
    return (f'<img class="ph" src="{S}{photo}" style="object-position:{pos}"><div class="shd2"></div>'
            f'<div class="tb tt" data-block><h2>{head}</h2>'+''.join(f'<p>{p}</p>' for p in paras)+'</div>')
B.CSS+='.shd2{position:absolute;inset:0;background:linear-gradient(#000e,#000b 30%,#0000 62%)}.tt{bottom:auto;top:170px}'
B.CSS+='.blr{position:absolute;left:300px;top:130px;width:800px;height:600px;backdrop-filter:blur(40px);-webkit-backdrop-filter:blur(40px)}'
B.CSS+='.shl{position:absolute;inset:0;background:linear-gradient(#fff0 30%,#fffe 62%,#fff)}.lt h2,.lt p{color:#1a1a1a;text-shadow:none}'
def light(photo,head,paras,pos):
    return (f'<img class="ph" src="{S}{photo}" style="object-position:{pos}"><div class="shl"></div>'
            f'<div class="tb lt" data-block><h2>{head}</h2>'+''.join(f'<p>{p}</p>' for p in paras)+'</div>')
P=[
 sl('../src4/v07.jpg','Дружишь только с парнями?',['Я так жила и считала себя пацанкой. Зря. Расскажу, что поменял один разговор.'],'50% 15%'),
 sl('../src4/v17.jpg','Меня тянуло к парням',['Они много мне дали в жизни, я их обожаю. С ними мне просто казалось проще.'],'50% 30%'),
 sl('../src4/v05.jpg','Но чувствам нужно понимание',['Говоришь о чувствах и правилах, а человек сам не знает, чего хочет и куда идёт. Строить не из чего.'],'50% 15%'),
 sl('../src4/v11.jpg','Недавно я поговорила с девчонкой',['И поняла: вот это понимание я так хотела получить от парней.'],'50% 15%'),
 sl('../src4/v20.jpg','Я думала, девочки это маникюр',['Мне казалось, это маникюрчики и миленькие штучки. А мне интересны маркетинг, съёмки, крипта и бокс.'],'50% 15%'),
 sl('../src4/v23.jpg','Оказалось, есть такие же',['Их меньше, но они есть. Начни с одного сообщения такой девчонке.'],'50% 15%'),
 light('../src4/p0651.jpg','Хочешь так же?',['Напиши мне в директ слово <b>СТУДИЯ</b>, и мы познакомимся. Давай дружить.','Эту карусель я наговорила голосом, дальше собрал ИИ.'],'50% 20%'),
]
if __name__=='__main__':B.render(D,P)
