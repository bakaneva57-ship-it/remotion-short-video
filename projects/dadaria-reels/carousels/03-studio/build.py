#!/usr/bin/env python3
"""Карусель 03 «Я сделала себе Студию» (механика Brave&Safe): HTML → PNG 1080×1350 через Chrome без окна."""
from pathlib import Path
import subprocess
D=Path(__file__).resolve().parent
CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CSS='''*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden;background:#0b0b0d;color:#f3f1ee;font-family:"Helvetica Neue",Arial,sans-serif}
.ph{position:absolute;left:0;top:0;width:1080px;object-fit:cover;display:block}
.lab{position:absolute;left:60px;top:56px;background:rgba(0,0,0,.62);color:#fff;font-size:30px;font-weight:700;letter-spacing:5px;padding:14px 30px;border-radius:40px}
.panel{position:absolute;left:0;right:0;bottom:0;background:#0b0b0d;padding:0 64px;display:flex;flex-direction:column;justify-content:center}
.t{font-size:50px;line-height:1.22;font-weight:600;letter-spacing:-.5px}.t span{color:#9a9a9a}
.n{position:absolute;right:60px;top:60px;font-size:28px;color:#fff;opacity:.85;background:rgba(0,0,0,.45);padding:10px 20px;border-radius:30px}
.menu{position:absolute;left:230px;top:70px;height:880px;border-radius:28px;box-shadow:0 0 0 2px #333}'''
# (фото, позиция по вертикали %, лейбл, высота панели, строки)
S=[('her2.jpg',12,'',470,['Три года я искала человека,<br>которому можно доверить операционку.','<span>Пока не поняла, что ищу не там.</span>']),
 ('her6.jpg',28,'КОМАНДА',380,['У меня был продукт, интенсив и команда.','<span>Всё было нормально, пока не перестало.</span>']),
 ('her3.jpg',40,'ПАРТНЁР',380,['Он мог пропасть на недели.','<span>Потом писал, что всё нормально.</span>']),
 ('her5.jpg',35,'Я ХОТЕЛА',380,['Мне важно быть на коннекте, на пульсе проекта.','<span>Он говорил: тебе вечно нужно быть на связи.</span>']),
 ('her7.jpg',32,'CLAUDE',380,['Ты уходишь — он работает. Приходишь — он работает.','<span>Выходных у него нет.</span>']),
 (None,0,'СТУДИЯ',380,['Теперь весь проект у меня перед глазами.','<span>Без звонков и «подожди».</span>']),
 ('her8.jpg',30,'',470,['Могу показать, как настроить агента,<br>который закроет роли людей.','<span>Подписывайся на мой Telegram-канал.</span>'])]
def build():
 for f in ['html','png']:(D/f).mkdir(exist_ok=True)
 for i,(ph,pos,lab,ph_h,lines) in enumerate(S,1):
  h=1350-ph_h
  img=(f'<img class="ph" style="height:{h}px;object-position:50% {pos}%" src="../src/{ph}">' if ph else
       f'<div style="position:absolute;left:0;top:0;width:1080px;height:{h}px;background:linear-gradient(135deg,#1c1d22,#2b2c33)"></div><img class="menu" style="left:300px;top:90px;height:{h-180}px" src="../src/studio-menu.png">')
  body=img+(f'<div class="lab">{lab}</div>' if lab else '')+f'<div class="n">{i}/7</div><div class="panel" style="height:{ph_h}px">'+''.join(f'<div class="t" style="margin-top:14px">{l}</div>' for l in lines)+'</div>'
  f=D/'html'/f'{i:02d}.html';f.write_text('<!doctype html><meta charset="utf-8"><style>'+CSS+'</style>'+body)
  r=subprocess.run([CH,'--headless=new','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--screenshot={D}/png/{i:02d}.png','--window-size=1080,1350',f.as_uri()],capture_output=True,timeout=40)
  if not (D/'png'/f'{i:02d}.png').exists():raise RuntimeError(r.stderr.decode())
 print(len(S),'слайдов')
if __name__=='__main__':build()
