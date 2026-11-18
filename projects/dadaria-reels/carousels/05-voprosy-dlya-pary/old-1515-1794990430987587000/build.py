#!/usr/bin/env python3
"""05-v2: мышление «проблема → MVP с ИИ», не продаём игру, кодовое слово ХОЧУ, слайды собраны ИИ."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'

B.CSS+='''
.veil3{position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.72),rgba(0,0,0,.18) 35%,rgba(0,0,0,.18) 58%,rgba(0,0,0,.88))}
.hd05{position:absolute;left:0;right:0;top:175px;text-align:center;font-family:Georgia,"Times New Roman",serif;font-style:italic;font-size:76px;line-height:1.1;font-weight:400;letter-spacing:-1px;color:#fff;text-shadow:0 3px 20px rgba(0,0,0,.95)}
.cap05{position:absolute;left:65px;right:65px;text-align:center;font-size:43px;line-height:1.26;font-weight:400;color:#fff;text-shadow:0 2px 16px rgba(0,0,0,.85)}
.yp05{position:absolute;left:65px;right:65px;border-radius:18px;background:#FFE033;color:#1a1a1a;padding:28px 36px;line-height:1.32;font-size:38px;font-weight:500;box-shadow:0 8px 32px rgba(0,0,0,.35)}
.gp05{position:absolute;left:65px;right:65px;border-radius:18px;background:#84CC16;color:#1a1a1a;padding:28px 36px;line-height:1.32;font-size:38px;font-weight:500;box-shadow:0 8px 32px rgba(0,0,0,.35)}
.wp05{position:absolute;left:65px;right:65px;border-radius:18px;background:rgba(250,251,253,.97);color:#17212b;padding:28px 36px;line-height:1.32;box-shadow:0 10px 40px rgba(0,0,0,.3)}
.meta05{position:absolute;left:65px;right:65px;font-size:29px;color:#fff;font-style:italic;text-align:center;text-shadow:0 1px 10px rgba(0,0,0,.8)}
'''

def ph(f): return f'<img class="ph" src="{F+f}">'
def v(): return '<div class="veil3"></div>'
def hd(t,top=175): return f'<div class="hd05" style="top:{top}px" data-block>{t}</div>'
def cap(t,top): return f'<div class="cap05" style="top:{top}px" data-block>{t}</div>'
def yp(t,top): return f'<div class="yp05" style="top:{top}px" data-block>{t}</div>'
def gp(t,top): return f'<div class="gp05" style="top:{top}px" data-block>{t}</div>'
def wp(t,top,size=36): return f'<div class="wp05" style="top:{top}px;font-size:{size}px" data-block>{t}</div>'
def meta(t,top=1240): return f'<div class="meta05" style="top:{top}px">{t}</div>'

META='Эта карусель тоже собрана с ИИ — я наговорила голосом'

P=[
# 1. Хук — зритель узнаёт себя
 B.hook(F+'IMG_0325_night1118.jpg',[
     'Как понять, твой это человек или нет?',
     'Я искала готовые вопросы.<br>И нашла кое-что получше.'
 ],top=220),

# 2. Гуглила — не то
 ph('IMG_3107.jpg')+v()+
 hd('Гуглила — не то')+
 cap('В интернете сразу про секс.<br>Мне хотелось сначала понять<br>более важные вещи.',1010),

# 3. Пробовала ChatGPT
 ph('IMG_3139.jpg')+v()+
 hd('Потом — ChatGPT')+
 cap('Выдавал шаблонные вопросы,<br>которые к реальной жизни<br>вообще не соотносятся.',1010),

# 4. И поняла — можно иначе
 ph('IMG_4656.jpg')+v()+
 hd('И я поняла')+
 cap('Можно попросить ИИ выбрать вопросы<br>из реальных книг<br>и упаковать в тему.',1010),

# 5. Пример вопросов
 ph('IMG_2547.jpg')+v()+
 hd('Например, такие темы',200)+
 yp('Как ведёт себя в ссоре?<br>Как договаривается о деньгах?<br>Какой жизни хочет дальше?',520)+
 cap('Вопросы из книг об отношениях —<br>не придуманные.',1070),

# 6. MVP с ИИ
 ph('IMG_4973.jpg')+v()+
 hd('Так работает MVP с ИИ',200)+
 gp('Возникла проблема →<br>поставила задачу ИИ →<br>первая версия готова.',510)+
 cap('Не нужно ждать<br>идеального продукта.',1060),

# 7. Шаблон + CTA
 ph('IMG_4111.jpg')+v()+
 hd('Попробуй сам',200)+
 wp('Пример запроса:<br>«Выбери вопросы из книг об отношениях<br>про [деньги / ссоры / планы на жизнь]»',430)+
 yp('Пиши <b>ХОЧУ</b> в директ — помогу собрать<br>свой мини-продукт с ИИ',900)+
 meta(META,1240),
]

if __name__=='__main__':B.render(D,P)
