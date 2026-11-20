"""Варианты раскладки с текстом снизу и без плашки на светлом поле."""
from approved_layout import B, slide as base_slide

B.CSS += """
.story-page .tb p span{background:transparent;color:#25212a;padding:0;border-radius:0}
.story-page .tb p em{color:var(--accent)}
.story-page.bottom .tb{order:1}
.story-page.bottom{padding-top:155px}
.story-page.type{
 justify-content:center;padding:160px 88px 110px;
 background:radial-gradient(ellipse at 100% 0%,var(--mat),transparent 65%),var(--paper)
}
.story-page.type .tb{border-top:4px solid var(--accent);padding-top:38px}
.story-page.type .tb h2{font-size:94px;line-height:1.02;color:var(--accent);margin-bottom:34px}
.story-page.type .tb p{font-size:46px;line-height:1.35}
.story-page.type .tb p+p{border-top:1px solid var(--accent);padding-top:22px;margin-top:22px}
.story-page.type.cover .tb h2{font-size:96px}
.story-page.type.bottom{justify-content:flex-end;padding-bottom:170px}
.story-page .note-panel{display:flex;flex-direction:column;gap:20px;justify-content:center;
 padding:60px;font:400 52px/1.24 Anticva,Georgia,serif;color:#49262c;text-align:center}
"""


def story(visual, title, paragraphs, *, order='top'):
    page = base_slide(visual or '', title, paragraphs, cover=order == 'cover')
    if order == 'bottom':
        page = page.replace('class="story-page"', 'class="story-page bottom"', 1)
    if visual is None:
        page = page.replace('class="story-page', 'class="story-page type', 1)
    return page


def note(text):
    return f'<div class="visual note-panel"><div data-block>{text}</div></div>'


def build_story10(folder, slides, *, html_only=False):
    """Сборка каркаса с общей нумерацией и раскладками."""
    import json
    from heardlib import build
    import layoutoverrides
    import textoverrides

    roles = ('Хук', 'Где я была', 'Что болело', 'Что пробовала и не вышло',
             'Поворот', 'Как сделала', 'Доказательство', 'Что стало',
             'Неожиданное / вывод', 'Призыв')
    B.CSS += """
.story-page .photo img{object-fit:cover;object-position:center 34%}
.story-page.cover .photo img{object-fit:contain}
.story-page.bg .photo{position:absolute;inset:0;height:100%;border-radius:0}
.story-page.bg .tb{position:relative;margin-top:auto;background:var(--paper);
 padding:26px 36px;border-radius:20px}
.story-page .count{position:absolute;right:64px;bottom:20px;color:var(--accent);
 background:var(--paper);border-radius:10px;padding:4px 14px;font-size:37px}
"""
    pages, structure = [], []
    for i, (role, (title, paragraphs, order, visual)) in enumerate(zip(roles, slides, strict=True), 1):
        page = story(visual, title, paragraphs, order=order)
        if order == 'bg':
            page = page.replace('class="story-page"', 'class="story-page bg"', 1)
        page = page.removesuffix('</section>') + f'<span class="count">{i} / 10</span></section>'
        pages.append((page, role))
        structure.append({'file': f'{i:02d}.png', 'step': role, 'layout': 'type' if visual is None else order})

    folder.mkdir(parents=True, exist_ok=True)
    if html_only:
        html_dir = folder / 'html'
        html_dir.mkdir(exist_ok=True)
        for i, (page, _) in enumerate(pages, 1):
            page = textoverrides.apply_page(folder, i, page)
            page = layoutoverrides.apply_page(folder, i, page)
            (html_dir / f'{i:02d}.html').write_text(
                '<!doctype html><meta charset="utf-8"><style>' + B.CSS + '</style>' + page,
                encoding='utf-8',
            )
    else:
        build(folder, pages, 'Каркас 10')
    (folder / 'structure.json').write_text(
        json.dumps({'slides': structure}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8',
    )
