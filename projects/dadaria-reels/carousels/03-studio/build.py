#!/usr/bin/env python3
"""03 по эталону 04: Anticva, фотографии без затемнения и чёрный фон только под строками."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
from heardlib import B, LOGO, build, grid, ph, text

FONT = (D.parent / '04-zavod/src/fonts/Anticva-Regular.otf').as_uri()
SHOT = (D / 'src/ready-card-full.png').as_uri()
B.CSS += f"@font-face{{font-family:Anticva;src:url('{FONT}');font-weight:400}}"
B.CSS += """
html,body{background:#fbf7f2;color:#20252b}
.page03{display:flex;flex-direction:column;gap:28px;height:100%;padding:160px 64px 70px}
.page03.cover{padding-top:70px}
.page03.cover .zone{order:-1}
.page03 .zone{position:relative;inset:auto;width:100%;height:auto;flex:1;min-height:0;
 background:#efe5de;border-radius:20px}
.page03 .grid{background:#fbf7f2}
.page03 img[src$="ready-card-full.png"]{object-fit:contain;background:#f2efeb}
.page03 .fade{display:none}
.page03 .tb{position:static;font-size:37px}
.page03 .tb h2{font:400 62px/1.1 Anticva,Georgia,serif;color:#20252b;letter-spacing:-.6px;
 -webkit-text-stroke:0;text-shadow:none;margin-bottom:18px}
.page03 .tb p{font-size:37px;font-weight:500;line-height:1.52;margin-top:6px}
.page03 .tb p span{background:#111;color:#fff;padding:4px 12px;border-radius:8px}
.page03 .tb p b{background:none;color:inherit;padding:0}
.page03 .logo{width:110px;height:110px;bottom:96px;right:90px}
"""

def slide(photo, head, paras, logo=False, cover=False):
    classes = 'page03 cover' if cover else 'page03'
    return f'<section class="{classes}">' + text(head, paras) + photo + (LOGO if logo else '') + '</section>'

items = [
    (slide(ph('../selfies-1118/jpg/IMG_0077.jpg', '50% 35%'),
           'Я устала страдать от человеческой безответственности.',
           ['Расскажу, как часть команды мне заменил Claude.'], cover=True), 'Хук'),
    (slide(ph('gallery-1119/IMG_6657.jpg', '50% 30%'), 'У меня был свой интенсив',
           ['Бизнес приносил 300–400 тысяч.',
            'В первый месяц пришло 80 человек, одна я не справлялась с заявками и попросила друга помочь с операционкой.']), 'Ситуация'),
    (slide(ph('gallery-1119/IMG_6546.jpg', '50% 35%'), 'А потом всё посыпалось',
           ['Первые пару месяцев было хорошо.',
            'Потом оказалось, что мы не готовы к масштабированию: система не выдержала.',
            'Клиенты писали с проблемами.',
            'Партнёр пропадал, а потом кинул меня на деньги.']), 'Проблема'),
    (slide(ph('IMG_9692.jpg', '50% 48%'), 'И снова искать человека?',
           ['Всё лето я грустила.',
            'Играла в плойку, восстанавливалась с ребятами. Мне было очень тяжело.',
            'Начинать с нуля с новым человеком я просто не могла.']), 'Что я почувствовала'),
    (slide(grid([('gallery-1119/IMG_1227.jpg', '50% 34%'), ('IMG_3880.jpg', '50% 40%')]),
           'Часть задач отдала Claude',
           ['Я погрузилась в Claude и поняла, насколько это круто: человека можно им заменить.',
            '1. Говорю голосом, что хочу получить.',
            '2. Claude собирает план и первую версию.',
            '3. Смотрю и говорю, что переделать.'], logo=True), 'Решение'),
    (slide(ph(SHOT, '50% 50%'),
           'Теперь я вижу результат',
           ['Открываю Студию и вижу свой ролик.',
            'Если нужно, оставляю правку голосом.',
            'Следующую версию снова смотрю сама.']), 'Результат'),
    (slide(ph('gallery-1119/IMG_1121.jpg', '50% 30%'), 'Начни с одной своей задачи',
           ['«Вот что я делаю: [описать задачу]. Вот пример нужного результата.',
            'Разбей работу на шаги. Что из этого можно передать ИИ? Если данных не хватает, спроси».',
            '<b>Первый результат проверь сама.</b>',
            'У меня тоже не всё выходит с первого раза.']), 'Как применить'),
    (slide(ph((D / 'src3/IMG_1160.jpg').as_uri(), '50% 50%'), 'Хочешь разобрать свою задачу?',
           ['Напиши мне «СТУДИЯ» в директ. Помогу понять, какую часть работы можно передать ИИ.',
            'Карусель сделала нейронка. Я наговорила её голосом.']), 'Призыв к действию'),
]

if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
