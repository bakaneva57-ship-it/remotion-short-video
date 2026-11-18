"""Варианты раскладки с текстом снизу и без плашки на светлом поле."""
from approved_layout import B, slide as base_slide

B.CSS += """
.story-page .tb p span{background:transparent;color:#25212a;padding:0;border-radius:0}
.story-page .tb p em{color:var(--accent)}
.story-page.bottom .tb{order:1}
.story-page.bottom{padding-top:155px}
.story-page .note-panel{display:flex;flex-direction:column;gap:20px;justify-content:center;
 padding:60px;font:400 52px/1.24 Anticva,Georgia,serif;color:#49262c;text-align:center}
"""


def story(visual, title, paragraphs, *, order='top'):
    page = base_slide(visual, title, paragraphs, cover=order == 'cover')
    if order == 'bottom':
        page = page.replace('class="story-page"', 'class="story-page bottom"', 1)
    return page


def note(text):
    return f'<div class="visual note-panel"><div data-block>{text}</div></div>'
