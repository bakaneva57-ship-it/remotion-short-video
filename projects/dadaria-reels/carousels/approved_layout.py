"""Раскладка для следующих каруселей после принятой 03."""
from pathlib import Path

from heardlib import B, LOGO

FONT = (Path(__file__).resolve().parent / '04-zavod/src/fonts/Anticva-Regular.otf').as_uri()
B.CSS += f"@font-face{{font-family:Anticva;src:url('{FONT}');font-weight:400}}"
B.CSS += """
html,body{background:var(--paper);color:#20252b}
.story-page{display:flex;flex-direction:column;gap:26px;height:100%;padding:160px 64px 70px}
.story-page.cover{padding-top:70px}
.story-page.cover .visual,.story-page.cover .zone{order:-1}
.story-page .zone,.story-page .visual{position:relative;inset:auto;width:100%;height:auto;
 flex:1;min-height:0;overflow:hidden;border-radius:20px;background:var(--mat)}
.story-page .grid{background:var(--paper)}
.story-page .fade{display:none}
.story-page .tb{position:static;font-size:37px}
.story-page .tb h2{font:400 60px/1.1 Anticva,Georgia,serif;color:#20252b;letter-spacing:-.6px;
 -webkit-text-stroke:0;text-shadow:none;margin-bottom:18px}
.story-page .tb p{font-size:37px;font-weight:500;line-height:1.52;margin-top:6px}
.story-page .tb p span{background:#111;color:#fff;padding:4px 12px;border-radius:8px}
.story-page .tb p b{background:none;color:inherit;padding:0}
.story-page .tb em{color:var(--on-black);font-style:normal}
.story-page .tb h2 em{color:var(--accent)}
.story-page .logo{width:110px;height:110px;bottom:96px;right:90px}
.visual img{display:block;width:100%;height:100%;object-fit:contain}
.visual.split{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,5fr);gap:6px}
.visual.split img:first-child{object-fit:cover}
.story-page .sample{font:500 37px/1.35 -apple-system,system-ui,sans-serif;
 display:flex;flex-direction:column;justify-content:center;gap:26px;padding:36px}
.sample .bubble{width:fit-content;padding:20px 26px;border-radius:20px;background:#fff9f7}
.sample .bubble:nth-child(2){align-self:flex-end;background:#fff0e6}
"""


def palette(paper, mat, accent, on_black):
    B.CSS += f':root{{--paper:{paper};--mat:{mat};--accent:{accent};--on-black:{on_black}}}'


def slide(photo, head, paras, logo=False, cover=False):
    title = f'<h2>{head}</h2>'
    copy = ''.join(f'<p><span>{paragraph}</span></p>' for paragraph in paras)
    classes = 'story-page cover' if cover else 'story-page'
    return (f'<section class="{classes}"><div class="tb" data-block>{title}{copy}</div>'
            + photo + (LOGO if logo else '') + '</section>')


def screen(file):
    return f'<figure class="visual"><img src="{file.as_uri()}" alt=""></figure>'


def comparison(photo, screenshot):
    return (f'<figure class="visual split"><img src="{photo.as_uri()}" alt="">'
            f'<img src="{screenshot.as_uri()}" alt=""></figure>')
