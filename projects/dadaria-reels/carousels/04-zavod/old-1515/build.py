#!/usr/bin/env python3
"""04-v2: один заголовок на слайд, жёлтые/зелёные подложки, сильная обложка, слайды собраны ИИ."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
S='../src/evidence-1118/'

B.CSS+='''
.veil2{position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.82),rgba(0,0,0,.78) 55%,rgba(0,0,0,.88))}
.hd04{position:absolute;left:65px;right:65px;font:italic 72px/1.1 Georgia,serif;letter-spacing:-1px;color:#fff;text-shadow:0 2px 24px rgba(0,0,0,.95)}
.cvhd{position:absolute;left:65px;right:65px;top:170px;font-weight:700;font-size:68px;line-height:1.08;letter-spacing:-1.5px;color:#fff;text-shadow:0 3px 28px rgba(0,0,0,.95)}
.cvsub{position:absolute;left:65px;right:65px;font-size:42px;line-height:1.3;color:rgba(255,255,255,.9);text-shadow:0 2px 16px rgba(0,0,0,.85)}
.yp{position:absolute;left:65px;right:65px;border-radius:18px;background:#FFE033;color:#1a1a1a;padding:28px 36px;line-height:1.32;font-size:38px;font-weight:500;box-shadow:0 8px 32px rgba(0,0,0,.35)}
.gp{position:absolute;left:65px;right:65px;border-radius:18px;background:#84CC16;color:#1a1a1a;padding:28px 36px;line-height:1.32;font-size:38px;font-weight:500;box-shadow:0 8px 32px rgba(0,0,0,.35)}
.wp{position:absolute;left:65px;right:65px;border-radius:18px;background:rgba(250,251,253,.97);color:#17212b;padding:28px 36px;line-height:1.32;box-shadow:0 10px 40px rgba(0,0,0,.3)}
.evb{position:absolute;margin:0;border-radius:18px;overflow:hidden;background:#fff;box-shadow:0 16px 44px rgba(0,0,0,.45)}
.evb img{display:block;width:100%;height:100%;object-fit:cover;object-position:left top}
.meta04{position:absolute;left:65px;right:65px;font-size:29px;color:#fff;font-style:italic;text-align:center;text-shadow:0 1px 10px rgba(0,0,0,.8)}
'''

def ph(f): return f'<img style="position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover" src="{F+f}">'
def v(): return '<div class="veil2"></div>'
def hd(t,top=170): return f'<div class="hd04" style="top:{top}px" data-block>{t}</div>'
def yp(t,top): return f'<div class="yp" style="top:{top}px" data-block>{t}</div>'
def gp(t,top): return f'<div class="gp" style="top:{top}px" data-block>{t}</div>'
def wp(t,top,size=38): return f'<div class="wp" style="top:{top}px;font-size:{size}px" data-block>{t}</div>'
def evb(f,top,left=65,w=950,h=400): return f'<figure class="evb" data-block style="top:{top}px;left:{left}px;width:{w}px;height:{h}px"><img src="{S+f}"></figure>'
def meta(t,top=1240): return f'<div class="meta04" style="top:{top}px">{t}</div>'

META='Эта карусель тоже собрана с ИИ — я наговорила голосом'

P=[
# 1. Обложка — один сильный заголовок
 ph('IMG_5838_night1118.jpg')+
 v()+
 '<div class="cvhd" data-block>Я собрала свою<br>монтажную студию,<br>не будучи<br>программистом</div>'+
 '<div class="cvsub" style="top:770px" data-block>Покажу, как работаю<br>над роликом изнутри</div>',

# 2. Нахожу тему
 ph('IMG_0965.jpg')+v()+
 hd('Нахожу тему')+
 evb('02-topics.png',310,65,950,500)+
 yp('Каждое утро — варианты роликов.<br>Выбираю то, про что мне самой есть что рассказать.',1065),

# 3. Согласую сценарий голосом
 ph('IMG_4877.jpg')+v()+
 hd('Сценарий и монтаж')+
 evb('03-montage.png',310,250,580,640)+
 wp('Сценарий согласую голосом.<br>Для монтажа показываю пример стиля.<br>На экране — мой готовый ролик.',1000,36),

# 4. Автопроверка
 ph('IMG_2416.jpg')+v()+
 hd('Сначала автопроверка')+
 gp('До меня ролик проходит проверку.<br>Технические ошибки ловит сам.',310)+
 evb('04-check-details.png',570,65,950,280)+
 wp('На экране — таймлайн ролика.<br>Смотрю результат и говорю,<br>что ещё нужно поправить.',935,37),

# 5. Правки рядом с роликом
 ph('IMG_7756.jpg')+v()+
 hd('Правки рядом с роликом')+
 evb('05-feedback.png',320,65,950,350)+
 yp('Говорю, что поменять — голосом или текстом.<br>Прямо под видео.',790)+
 wp('«Здесь грустная история.<br>Давай фото без улыбки».',1080,37),

# 6. Результат
 ph('IMG_8980.jpg')+v()+
 hd('Результат — здесь же')+
 evb('06-ready.png',310,65,950,450)+
 wp('Скачиваю ролик. Описание тоже здесь —<br>можно скопировать.',895),

# 7. CTA
 ph('IMG_9692.jpg')+v()+
 hd('Хочешь собрать такую же?')+
 gp('Пиши в директ — расскажу,<br>как поставить такой процесс под себя.',340)+
 wp('Загрузи исходник, покажи пример стиля.<br>Объясни голосом, что хочешь. Дальше — ИИ.',600)+
 meta(META,1242),
]

if __name__=='__main__':B.render(D,P)
