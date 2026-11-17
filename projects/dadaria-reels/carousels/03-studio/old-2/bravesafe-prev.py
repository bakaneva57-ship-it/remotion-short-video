#!/usr/bin/env python3
"""Общая раскладка рефа Brave&Safe (tashatale, DfuZPWXjTOo) для каруселей 1080×1350: HTML → PNG через Chrome. Мерки — knowledge/research/2026-11-18-карусель-brave-safe.md."""
from pathlib import Path
import subprocess
CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CSS='''*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden;background:#000;color:#fff;font-family:-apple-system,"SF Pro Text","SF Pro Display",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.ph{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}
.shade{position:absolute;inset:0}
.hook{position:absolute;left:0;right:0;text-align:center;font-size:58px;line-height:49px;font-weight:600;letter-spacing:-.2px;text-shadow:0 2px 14px rgba(0,0,0,.35)}
.hook p+p{margin-top:48px}
.name{position:absolute;left:0;right:0;top:100px;text-align:center;font-size:74px;line-height:76px;font-weight:500;letter-spacing:-.3px;text-shadow:0 2px 14px rgba(0,0,0,.35)}
.cap{position:absolute;left:0;right:0;text-align:center;font-size:40px;line-height:38px;font-weight:500;text-shadow:0 2px 12px rgba(0,0,0,.5);padding:0 150px}
.scr{position:absolute;border-radius:28px;box-shadow:0 0 0 1px #222}
'''
def render(D,pages):
    (D/'html').mkdir(exist_ok=True);(D/'png').mkdir(exist_ok=True)
    for i,b in enumerate(pages,1):
        f=D/'html'/f'{i:02d}.html';f.write_text('<!doctype html><meta charset="utf-8"><style>'+CSS+'</style>'+b)
        out=D/'png'/f'{i:02d}.png'
        r=subprocess.run([CH,'--headless=new','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--screenshot={out}','--window-size=1080,1350',f.as_uri()],capture_output=True,timeout=60)
        if not out.exists():raise RuntimeError(r.stderr.decode())
    print(len(pages),'слайдов')
def hook(photo,paras,top=170,shade=True):
    s=('<div class="shade" style="background:linear-gradient(#0006,#0000 38%)"></div>' if top<600 else '<div class="shade" style="background:linear-gradient(#0000 55%,#000a)"></div>') if shade else ''
    return f'<img class="ph" src="{photo}">{s}<div class="hook" style="top:{top}px">'+''.join(f'<p>{p}</p>' for p in paras)+'</div>'
def named(photo,name,cap,cap_top=1010):
    return (f'<img class="ph" src="{photo}"><div class="shade" style="background:linear-gradient(#0005,#0000 22%,#0000 62%,#0008)"></div>'
            f'<div class="name">{name}</div><div class="cap" style="top:{cap_top}px">{cap}</div>')
def screen(img,paras,left,top,w,top_text=170):
    """чёрный слайд как у рефа со скрином-чата: текст + скрин."""
    return (f'<div class="hook" style="top:{top_text}px">'+''.join(f'<p>{p}</p>' for p in paras)+f'</div><img class="scr" style="left:{left}px;top:{top}px;width:{w}px" src="{img}">')
