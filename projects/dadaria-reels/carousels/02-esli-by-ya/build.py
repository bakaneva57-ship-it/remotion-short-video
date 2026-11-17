#!/usr/bin/env python3
"""Повтор геометрии @alex.itd: 17 слайдов HTML → PNG 1080×1350; исходники сохраняются."""
from pathlib import Path
import subprocess, json, html
from PIL import Image, ImageOps
D=Path(__file__).resolve().parent
CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
# Координаты нормализованы: скриншотные панели и чужие лица исключены из кадра.
Q=[('городом','Сеул.',2,('сеул_40',(0,.415,.85,.55)),('сеул_39',(.51,.16,1,.305))),
 ('временем года','Зима.',5,('снег_2',(0,.0,1,.24)),('снег_4',(.02,.08,.45,.80))),
 ('цветком','Роза.',3,('цветок_4',(.14,.59,.96,.76)),('цветок_10',(.02,.20,.98,.77))),
 ('стихией','Вода.',8,('водопад_1',None),('водопад_10',None)),
 ('работой','Продюсер.',7,('ноутбук_2',None),('ноутбук_10',None)),
 ('эстетикой','Техно-минимализм.',6,('ноутбук_8',None),('ноутбук_9',None)),
 ('местом силы','Океан.',4,('море_5',None),('море_6',None)),
 ('временем суток','Ночь.',1,('город_9',None),('ночь_2',(.02,.08,.98,.50)))]
CSS='''*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden;background:#000;color:#ececec;font-family:"Helvetica Neue",Arial,sans-serif;font-weight:400} .bubble{position:absolute;right:80px;background:#080867;border-radius:54px;font-size:32px;line-height:48px;padding:22px 36px}.answer{position:absolute;left:90px;font-size:32px;line-height:44px}.icons{position:absolute;left:90px;display:flex;gap:28px;color:#8d9090}.icons svg{width:32px;height:32px;stroke:currentColor;stroke-width:1.8;fill:none;stroke-linecap:round;stroke-linejoin:round}.strip{display:block;width:1080px;height:450px;object-fit:cover}.portrait{position:absolute;right:80px;top:119px;width:285px;height:425px;object-fit:cover;border-radius:48px}'''
PATHS=['<rect x="8" y="4" width="12" height="14" rx="2"/><path d="M6 8H4v14h12v-2"/>','<path d="M8 11l4-7c3 0 1 7 1 7h6c3 0 0 10-2 10H8zM4 11h4v10H4z"/>','<path d="M8 13l4 7c3 0 1-7 1-7h6c3 0 0-10-2-10H8zM4 3h4v10H4z"/>','<path d="M3 9h4l6-5v16l-6-5H3zM17 8q6 4 0 8M20 5q9 7 0 14"/>','<path d="M12 16V3m-5 5 5-5 5 5M5 13v8h14v-8"/>','<circle cx="4" cy="12" r=".8"/><circle cx="12" cy="12" r=".8"/><circle cx="20" cy="12" r=".8"/>']
def icons(y):return f'<div class="icons" style="top:{y}px">'+''.join(f'<svg viewBox="0 0 24 24">{s}</svg>' for s in PATHS)+'</div>'
def bubble(text,y):return f'<div class="bubble" style="top:{y}px">{text}</div>'
def answer(text,y):return f'<div class="answer" style="top:{y}px">{text}</div>'+icons(y+78)
def photo(src,out,crop=None):
 im=ImageOps.exif_transpose(Image.open(src)).convert('RGB')
 if crop:
  w,h=im.size;im=im.crop(tuple(round(n*(w if i%2==0 else h)) for i,n in enumerate(crop)))
 im.save(out,quality=95)
def build():
 for folder in ['png','html','assets','qa']:(D/folder).mkdir(exist_ok=True)
 pages=['<img class="portrait" src="../src/her/6.jpg">'+bubble('Рассмотри это фото<br>Просто рассмотри',563)+answer('Внимательно рассмотрел.',778)+bubble('только сухие короткие ответы',950)+answer('Принято.',1116)]
 manifest=[]
 for q,a,her,top,bottom in Q:
  pages.append(bubble('если бы я была '+q,570)+answer(html.escape(a),780))
  parts=[]
  for k,(name,crop) in enumerate([top,(f'her/{her}',None),bottom]):
   src=D/'src'/('her/'+str(her)+'.jpg' if k==1 else 'theme/'+name+'.jpg')
   dest=D/'assets'/f'{len(pages)+1:02d}-{k}.jpg';photo(src,dest,crop)
   position={1:35,2:29,3:48,4:39,5:45,6:44,7:46,8:48}.get(her,50) if k==1 else 50
   parts.append(f'<img class="strip" style="object-position:50% {position}%" src="../assets/{dest.name}">')
  pages.append(''.join(parts));manifest.append(dict(question=q,answer=a,her=her,top=top,bottom=bottom))
 for i,body in enumerate(pages,1):
  f=D/'html'/f'{i:02d}.html';f.write_text('<!doctype html><meta charset="utf-8"><style>'+CSS+'</style>'+body)
  r=subprocess.run([CH,'--headless=new','--disable-gpu','--hide-scrollbars','--no-pdf-header-footer','--force-device-scale-factor=1',f'--screenshot={D}/png/{i:02d}.png','--window-size=1080,1350',f.as_uri()],capture_output=True,timeout=35)
  if r.returncode or not (D/'png'/f'{i:02d}.png').exists():raise RuntimeError(r.stderr.decode())
 (D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 print(f'{len(pages)} слайдов')
if __name__=='__main__':build()
