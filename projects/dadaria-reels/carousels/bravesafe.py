#!/usr/bin/env python3
"""Общая раскладка рефа Brave&Safe (tashatale, DfuZPWXjTOo) для каруселей 1080×1350: HTML → PNG через Chrome. Мерки — knowledge/research/2026-11-18-карусель-brave-safe.md."""
from pathlib import Path
import subprocess, time, shutil
CH='/Users/darabakaneva/content-factory/engine/remotion/node_modules/.remotion/chrome-headless-shell/mac-arm64/chrome-headless-shell-mac-arm64/chrome-headless-shell'  # без иконки в Доке (19.11)
CSS='''*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden;background:#000;color:#fff;font-family:-apple-system,"SF Pro Text","SF Pro Display",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.ph{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}
.shade{position:absolute;inset:0}
.hook{position:absolute;left:0;right:0;text-align:center;font-size:58px;line-height:49px;font-weight:600;letter-spacing:-.2px;text-shadow:0 2px 14px rgba(0,0,0,.35)}
.hook p+p{margin-top:48px}
.name{position:absolute;left:0;right:0;top:100px;text-align:center;font-family:Georgia,"Times New Roman",serif;font-style:italic;font-size:84px;line-height:94px;font-weight:400;letter-spacing:-1px;text-shadow:0 2px 14px rgba(0,0,0,.35)}
.cap{position:absolute;left:0;right:0;text-align:center;font-size:42px;line-height:46px;font-weight:400;text-shadow:0 2px 12px rgba(0,0,0,.5);padding:0 90px}
.scr{position:absolute;border-radius:28px;box-shadow:0 0 0 1px #222}
'''
def render(D,pages):
    (D/"review-policy.json").write_text('{"required":true,"contrast_required":true,"reason":"Новая сборка: Проверяющий и Критик до показа"}\n')
    (D/'html').mkdir(exist_ok=True);(D/'png').mkdir(exist_ok=True)
    # Более короткая версия не наследует хвост; ничего не удаляем, переносим в архив.
    for sub, ext in [('html', '.html'), ('png', '.png')]:
        expected = {f'{i:02d}{ext}' for i in range(1, len(pages)+1)}
        for stale in (D/sub).glob('*'+ext):
            if stale.name not in expected:
                archive = D / f'old-tail-{time.time_ns()}' / sub
                archive.mkdir(parents=True)
                shutil.move(str(stale), str(archive/stale.name))

    import textoverrides
    for i,b in enumerate(pages,1):
        b=textoverrides.apply_page(D,i,b)  # ручные правки из Студии (src/text-overrides.json)
        f=D/'html'/f'{i:02d}.html';f.write_text('<!doctype html><meta charset="utf-8"><style>'+CSS+'</style>'+b)
        out=D/'png'/f'{i:02d}.png'
        r=subprocess.run([CH,'--headless=new','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--screenshot={out}','--window-size=1080,1350',f.as_uri()],capture_output=True,timeout=60)
        if r.returncode or not out.exists():raise RuntimeError(r.stderr.decode())
    print(len(pages),'слайдов')
def hook(photo,paras,top=170,shade=True):
    s=('<div class="shade" style="background:linear-gradient(#0006,#0000 38%)"></div>' if top<600 else '<div class="shade" style="background:linear-gradient(#0000 55%,#000a)"></div>') if shade else ''
    return f'<img class="ph" src="{photo}">{s}<div class="hook" style="top:{top}px">'+''.join(f'<p>{p}</p>' for p in paras)+'</div>'
def named(photo,name,cap,cap_top=1010):
    return (f'<img class="ph" src="{photo}"><div class="shade" style="background:linear-gradient(#0005,#0000 22%,#0000 55%,#000c)"></div>'
            f'<div class="name">{name}</div><div class="cap" style="top:{cap_top}px">{cap}</div>')
def screen(img,paras,left,top,w,top_text=170):
    """чёрный слайд как у рефа со скрином-чата: текст + скрин."""
    return (f'<div class="hook" style="top:{top_text}px">'+''.join(f'<p>{p}</p>' for p in paras)+f'</div><img class="scr" style="left:{left}px;top:{top}px;width:{w}px" src="{img}">')

# --- типы слайдов 6 и 8 рефа (разбор: knowledge/research/2026-11-18-карусель-brave-safe.md) ---
CSS+='''.icon{position:absolute;left:472px;width:136px;height:136px;border-radius:32px;display:flex;align-items:center;justify-content:center;font-weight:700;color:#fff;box-shadow:0 4px 22px rgba(0,0,0,.35)}
.lab{position:absolute;left:0;right:0;text-align:center;font-size:27px;line-height:30px;font-weight:600;text-shadow:0 2px 10px rgba(0,0,0,.55)}
.half{position:absolute;left:0;width:1080px;height:675px;object-fit:cover}
'''
def icon(glyph,top,bg='linear-gradient(145deg,#7a5cff,#2b1a6b)',size=58):
    return f'<div class="icon" style="top:{top}px;background:{bg};font-size:{size}px">{glyph}</div>'
def split(top_photo,bot_photo,glyph,label,cap,top_pos='50% 50%',bot_pos='50% 50%',bg='linear-gradient(145deg,#7a5cff,#2b1a6b)',size=58):
    """тип рефа №6: два фото 50/50, иконка на стыке, название под ней, подпись внизу"""
    return (f'<img class="half" style="top:0;object-position:{top_pos}" src="{top_photo}"><img class="half" style="top:675px;object-position:{bot_pos}" src="{bot_photo}">'
            '<div class="shade" style="background:linear-gradient(#0000 52%,#000c)"></div>'
            f'{icon(glyph,607,bg,size)}<div class="lab" style="top:752px">{label}</div><div class="cap" style="top:1000px">{cap}</div>')
def final(photo,cap,glyph,label,cap_top=880,bg='linear-gradient(145deg,#7a5cff,#2b1a6b)',size=58,pos='50% 50%'):
    """тип рефа №8: атмосферное фото, подпись, иконка внизу, название под ней"""
    return (f'<img class="ph" style="object-position:{pos}" src="{photo}"><div class="shade" style="background:linear-gradient(#0000 40%,#000b)"></div>'
            f'<div class="cap" style="top:{cap_top}px">{cap}</div>{icon(glyph,1090,bg,size)}<div class="lab" style="top:1236px">{label}</div>')
