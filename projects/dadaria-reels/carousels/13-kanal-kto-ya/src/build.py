#!/usr/bin/env python3
"""13: нейронка прочитала мой канал за год. v3 20.11: каркас 10 «история» (research/2026-11-20-карусели-как-делают-другие.md),
её слова из поста tg-002 и правки ev-20261120-014308-ef15 («минимум 10 слайдов… предпоследние ни о чём… менять расположение»).
Фото — только её ✓ (knowledge/photo-pick.json)."""
import sys
from pathlib import Path
D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))
from approved_layout import B, palette, screen
from heardlib import build
from story_layout import story
palette('#fff6f4', '#f5e3e5', '#9a365e', '#ffc2d9')
B.CSS += """
.story-page .visual{flex:1 1 0;min-height:0;overflow:hidden}
.story-page .visual.photo img{object-fit:cover;object-position:center 30%}
.story-page.small .visual{flex:0 1 440px;width:72%;align-self:center}
.story-page.bg .tb{max-width:860px;margin:auto 0 0;background:#fff6f4;padding:30px 40px;border-radius:24px;z-index:1}
.story-page.bg .visual{position:absolute;inset:0;width:100%;height:100%;border-radius:0}
.story-page.bg .visual img{object-fit:cover;object-position:center 30%}
"""
G = D.parent.parent / 'media/photo-pool'
def p(n):
    return screen(G / n).replace('class="visual"', 'class="visual photo"')
def bg(slide):
    return slide.replace('class="story-page"', 'class="story-page bg"', 1)
S = [
    # 01 — хук (её слова из tg-002 заголовка)
    (p('gallery-1119/IMG_1797.jpg'), 'Дала нейронке прочитать весь свой канал за год. Вот что получилось',
     [], 'cover', 'Хук'),
    # 02 — проблема (её слова из tg-002: "началось все с проблемы")
    (p('gallery-1119/IMG_9118.jpg'), 'Началось с проблемы',
     ['Решила настроить карусели в своей контент-студии.',
      'Текст выходил сухой, шаблонный. Как будто не я писала.'], 'small', 'Где я была'),
    # 03 — что сделала (её слова из tg-002)
    (p('gallery-1119/IMG_5548.jpg'), 'Я подумала: что если дать ей мои примеры?',
     ['Научить формулировать, как я.'], 'top', 'Идея'),
    # 04 — что загрузила (её слова tg-002)
    (p('gallery-1119/IMG_2487.jpg'), 'Выгрузила свой Telegram-канал',
     ['209 постов с января. Все мои «ппц», «карл», ночные отчёты из челленджа, провалы, Бали, бывший партнёр.'], 'bg', 'Что загрузила'),
    # 05 — голосовые (её слова tg-002)
    (p('gallery-1119/IMG_3757.jpg'), 'Плюс часы голосовых',
     ['Переведённые в текст. В одном личном канале — пять часов голосовух.'], 'bottom', 'Что добавила'),
    # 06 — результат (её слова tg-002)
    (p('gallery-1119/IMG_1310.jpg'), 'Попросила написать пост моим голосом',
     ['И он вышел такой, что я бы сама себя не отличила.'], 'top', 'Результат'),
    # 07 — поворот: ревью себя (её слова tg-002)
    (p('gallery-1119/IMG_9176.jpg'), 'А дальше мне стало интересно',
     ['А что если сделать ревью СЕБЯ?',
      'Полноценный разбор личности по тому, что ты сам о себе говоришь.'], 'bottom', 'Поворот'),
    # 08 — ощущение (её слова tg-002)
    (p('gallery-1119/1A27DAE2-8B1E-48B8-AF41-64ED815D526A.jpg'), 'Честно — было странно и приятно одновременно',
     ['Как будто кто-то очень внимательно тебя слушал целый год.'], 'top', 'Ощущение'),
    # 09 — шок (её правка ev-20261120-014308-ef15)
    (p('gallery-1119/c0f588333d16e92d7c2812376bcfcf59.jpg'), 'Я была в шоке, что она может сказать',
     ['Об этом напишу следующий пост.'], 'bg', 'Дальше'),
    # 10 — CTA (её слова ev-20261120-014308-ef15)
    (p('IMG_2479.jpg'), 'Подписывайтесь',
     ['Расскажу, как ещё можно автоматизировать жизнь с помощью нейронок.'], 'cover', 'Призыв'),
]
if __name__ == '__main__':
    import argparse, json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, default=D)
    parser.add_argument('--html-only', action='store_true')
    args = parser.parse_args()
    out = []
    for v, t, ps, o, step in S:
        sl = story(v, t, ps, order='top' if o in ('bg', 'small') else o)
        if o == 'small':
            sl = sl.replace('class="story-page"', 'class="story-page small"', 1)
        out.append((bg(sl) if o == 'bg' else sl, step))
    if args.html_only:
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=True)
        html_dir = output / 'html'
        html_dir.mkdir(exist_ok=True)
        for i, (page, _) in enumerate(out, 1):
            (html_dir / f'{i:02d}.html').write_text(
                '<!doctype html><meta charset="utf-8"><style>' + B.CSS + '</style>' + page,
                encoding='utf-8',
            )
        structure = {'slides': [{'file': f'{i:02d}.png', 'step': step} for i, (_, step) in enumerate(out, 1)]}
        (output / 'structure.json').write_text(json.dumps(structure, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    else:
        build(D, out, __doc__)
