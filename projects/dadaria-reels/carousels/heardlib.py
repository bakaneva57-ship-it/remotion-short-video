#!/usr/bin/env python3
"""Общая раскладка каруселей по HEARD.md (19.11): заголовок PT Serif Bold жёлтый с обводкой без плашки, текст SF Pro на плашке по размеру строк,
текст выше, фото в нижней зоне (лицо не закрыто), коллаж 2-4 фото, значок Claude. Структура слайдов пишется в structure.json."""
import json, shutil, time, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bravesafe as B
M = Path(__file__).resolve().parents[1] / 'media'
POOL = 'file://' + str(M / 'photo-pool') + '/'
SELF = 'file://' + str(M / 'selfies-1118/jpg') + '/'
B.CSS += '''
html,body{background:#000}
.zone{position:absolute;left:0;top:400px;width:1080px;height:950px;overflow:hidden;background:#000}
.zone img.ph{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.grid{position:absolute;inset:0;display:grid;gap:6px;background:#000}
.grid img{width:100%;height:100%;object-fit:cover;display:block}
.fade{position:absolute;left:0;top:400px;width:1080px;height:300px;background:linear-gradient(#000 0,#000c 45%,#0000)}
.tb{position:absolute;left:64px;right:64px;top:170px;font-size:40px}
.tb h2{font-family:"PT Serif","PT Serif Caption",Georgia,serif;font-weight:700;font-size:64px;line-height:1.1;color:#ffe14d;letter-spacing:-.5px;-webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 3px 14px rgba(0,0,0,.6);margin-bottom:26px}
.tb p{font-family:"Helvetica Neue","SF Pro Text",Arial,sans-serif;font-weight:600;font-size:40px;line-height:1.6;margin-top:6px}
.tb p span{background:rgba(12,12,14,.84);color:#fff;padding:4px 16px;border-radius:12px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.tb p b{background:#ffe14d;color:#111;padding:0 6px;border-radius:6px;font-weight:700}
.logo{position:absolute;right:56px;bottom:60px;width:150px;height:150px}
.bub{position:absolute;padding:28px 34px;border-radius:30px;font:600 40px/1.3 "Helvetica Neue",Arial,sans-serif;color:#17151c;width:640px}
'''
def ph(name, pos='50% 30%', zoom=1.0, origin='50% 30%', pool=True):
    src = name if name.startswith('file:') else (POOL if pool else SELF) + name
    st = f'object-position:{pos};' + (f'transform:scale({zoom});transform-origin:{origin};' if zoom != 1 else '')
    return f'<div class="zone"><img class="ph" src="{src}" style="{st}"></div><div class="fade"></div>'
def grid(items, cols=2):
    """items: [(file, pos)] 2-4 фото; 3 -> первое во всю левую колонку"""
    n = len(items); rows = 1 if n == 2 else 2
    imgs = ''.join(f'<img src="{(POOL if not f.startswith("file:") else "")+f}" style="object-position:{p}">' for f, p in items)
    tpl = f'grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-rows:{"minmax(0,1fr)" if n==2 else "minmax(0,1fr) minmax(0,1fr)"}'
    if n == 3: imgs = imgs.replace('<img', '<img style="grid-row:1/3"', 1) if False else imgs
    return f'<div class="zone"><div class="grid" style="{tpl}">{imgs}</div></div><div class="fade"></div>'
LOGO = ('<svg class="logo" viewBox="-100 -100 200 200">' + ''.join(
    f'<line x1="0" y1="-30" x2="0" y2="{-92 if i%2==0 else -74}" stroke="#d97757" stroke-width="15" stroke-linecap="round" transform="rotate({i*30})"/>' for i in range(12)) + '</svg>')
def text(head, paras, top=170):
    return (f'<div class="tb" data-block style="top:{top}px"><h2>{head}</h2>' + ''.join(f'<p><span>{p}</span></p>' for p in paras) + '</div>')
def slide(photo, head, paras, logo=False, top=170):
    return photo + text(head, paras, top) + (LOGO if logo else '')
def build(D, items, doc):
    """items: [(html, шаг структуры)]; пишет structure.json рядом, затем рендерит"""
    for sub in ('png', 'html'):
        pass
    stamp = time.strftime('%Y%m%d-%H%M%S')
    old = D / f'old-heard-{stamp}'
    for f in () if list(D.glob('old-heard-*')) else ('png', 'html', 'caption.txt', 'build.py'):
        s = D / f
        if s.exists():
            old.mkdir(exist_ok=True); shutil.copytree(s, old / f) if s.is_dir() else shutil.copy2(s, old / f)
    B.render(D, [h for h, _ in items])
    (D / 'structure.json').write_text(json.dumps({'slides': [{'file': f'{i:02d}.png', 'step': s} for i, (_, s) in enumerate(items, 1)]}, ensure_ascii=False, indent=1) + '\n')
