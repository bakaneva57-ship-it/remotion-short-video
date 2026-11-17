#!/usr/bin/env python3
"""Карусель «Завод»: реальные фото + скрины Студии, 6 слайдов HTML → PNG 1080×1350 (формат как 02-esli-by-ya)."""
from pathlib import Path
import subprocess, json
from PIL import Image
D=Path(__file__).resolve().parent
CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CSS='''*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden;background:#000;color:#ececec;font-family:"Helvetica Neue",Arial,sans-serif}
.tag{position:absolute;left:80px;top:70px;background:#080867;border-radius:40px;font-size:30px;letter-spacing:3px;padding:14px 34px}
.t{position:absolute;left:80px;right:80px;font-size:54px;line-height:68px;font-weight:500}
.s{position:absolute;left:80px;right:80px;font-size:32px;line-height:46px;color:#9a9da0}
.shot{position:absolute;left:80px;width:920px;border-radius:36px;}
.photo{position:absolute;object-fit:cover;border-radius:48px}
.cta{position:absolute;left:80px;right:80px;bottom:70px;background:#080867;border-radius:54px;font-size:34px;line-height:48px;padding:26px 40px}
li{list-style:none;margin-bottom:8px}'''
def crop(src,out,box):
    im=Image.open(D/'src'/src).convert('RGB');im.crop(box).save(D/'assets'/out,quality=95)
crop('plan.png','plan.jpg',(216,71,1316,700))
crop('studio.png','studio.jpg',(216,20,1005,460))
crop('ready.png','ready.jpg',(216,295,810,700))
crop('car.png','car.jpg',(216,20,1408,520))
def shot(f,top,h):return f'<img class="shot" style="top:{top}px;" src="../assets/{f}">'
def role(tag,t,s,img,top,h):
    return f'<div class="tag">{tag}</div><div class="t" style="top:170px">{t}</div><div class="s" style="top:420px">{s}</div>'+shot(img,top,h)
pages=[
 '<img class="photo" style="left:80px;top:80px;width:920px;height:760px;object-position:50% 45%" src="../src/head.jpg">'
 '<div class="t" style="top:890px;font-size:62px;line-height:80px">Я собрала себе команду.<br>Она не устаёт и не обижается.</div>'
 '<div class="s" style="top:1180px">Месяц, и у меня есть Студия. Вот кто там живёт →</div>',
 role('ПРОДЮСЕР','Я хотела снять один ролик. Он спросил, что я продаю, кому и зачем.','Это не придирка. Это первый вопрос, который я раньше пропускала.','plan.jpg',640,0),
 role('МОНТАЖЁР','Я говорю: сделай как в рефе. Мы месяц учились понимать эту фразу одинаково.','Теперь «как в рефе» это конкретные секунды и решения, а не ощущение.','studio.jpg',600,0),
 role('ПРОВЕРЯЮЩИЙ','«Собрал» ещё не значит «сделал». Он возвращает работу, пока балл меньше 85.','Мне нравится, что у него нет настроения. Только критерии.','ready.jpg',570,0),
 '<div class="tag">Я</div><div class="t" style="top:170px">Вкус, решения, тема, стиль пока мои. Это та часть, которую не хочу передавать.</div>'
 '<div class="s" style="top:400px">Команда виртуальная. Смысл настоящий.</div>'
 '<img class="photo" style="left:190px;top:500px;width:700px;height:760px;object-position:50% 30%" src="../src/glasses.jpg">',
 '<div class="tag">ИТОГ</div><div class="t" style="top:170px">За месяц у меня появились:<ul style="margin-top:20px;font-size:46px;line-height:60px;font-weight:400"><li>интерфейс Студии</li><li>три роли в команде</li><li>первые ролики и карусели</li></ul></div>'
 +shot('car.jpg',560,0)+'<div class="s" style="top:1010px">Я всё ещё продюсер. Просто теперь с системой.</div>'
 '<div class="cta">Сохрани, если хочешь систему вместо хаоса. Хочешь так же: напиши мне, разберёмся.</div>']
for i,b in enumerate(pages,1):
    f=D/'html'/f'{i:02d}.html';f.write_text('<!doctype html><meta charset="utf-8"><style>'+CSS+'</style>'+b)
    r=subprocess.run([CH,'--headless=new','--disable-gpu','--hide-scrollbars','--no-pdf-header-footer','--force-device-scale-factor=1',f'--screenshot={D}/png/{i:02d}.png','--window-size=1080,1350',f.as_uri()],capture_output=True,timeout=40)
    if not (D/'png'/f'{i:02d}.png').exists():raise RuntimeError(r.stderr.decode())
print(len(pages),'слайдов')
