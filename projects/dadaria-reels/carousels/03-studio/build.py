#!/usr/bin/env python3
"""Ночная правка03: сильный личный хук, проблема→решение→применение, смысловые фото и измеряемый контраст."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
B.CSS+='''
.bg{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}
.dim{position:absolute;inset:0;background:linear-gradient(#0008,#0005 50%,#000c)}
.block{position:absolute;left:64px;width:952px;border-radius:18px;padding:28px 32px;box-sizing:border-box;background:rgba(12,24,34,.94);color:white;font-size:43px;line-height:1.28}
.heading{font:italic 66px/1.12 Georgia,serif;letter-spacing:-1px}
.paper{background:#f0f3dd;color:#14212b}
.lime{background:#d3ff83;color:#15210b}
.screen{position:absolute;left:64px;width:952px;border-radius:16px;overflow:hidden;background:#fff;margin:0}
.screen img{width:100%;height:100%;object-fit:contain;display:block}
'''
def bg(photo,body):return f'<img class="bg" src="{F+photo}"><div class="dim"></div>'+body
def box(text,top,kind='',size=43):
    tag='h1' if kind=='heading' else 'div'
    return f'<{tag} class="block {kind}" data-block style="top:{top}px;font-size:{size}px">{text}</{tag}>'
def head(text):return f'<h1 class="block heading" data-block style="top:175px">{text}</h1>'
def shot(file,top,height):return f'<figure class="screen" data-block style="top:{top}px;height:{height}px"><img src="../src/{file}" alt="Настоящий экран моей Студии"></figure>'
P=[
 bg('IMG_0353.jpg',box('Я устала страдать<br>от человеческой<br>безответственности.',180,'heading',68)+box('И начала передавать часть работы ИИ.<br>Покажу, как попробовать это у себя.',760,'paper',44)),
 bg('IMG_6288_work1118.jpg',head('У меня был свой интенсив')+box('Интенсив работал, была команда.<br>Я хотела масштабироваться<br>и позвала друга в проект.',950,'paper',44)),
 head('Что пошло не так')+box('Клиенты писали с проблемами.<br>Команда не справлялась.<br><br>Партнёр мог просто не выйти на связь.<br>А потом ещё и кинул меня на деньги.',420,'paper',44),
 head('Мне нужно было понимать')+box('Что происходит с проектом?<br>Что уже сделали, где нужна я?<br><br>А теперь ещё и искать человека,<br>передавать ему всю работу с нуля.<br>Для меня это было сложно.',410,'paper',44),
 bg('IMG_3880.jpg',head('Часть задач отдала Claude')+box('Это ИИ-помощник.<br>Собрать план, подготовить ролик,<br>внести правки — это я отдаю ему.<br><br>Потом смотрю результат<br>и говорю, что поменять.',820,'paper',42)),
 head('Ролик и правки — рядом')+shot('ready-card.png',375,450)+box('Готовый ролик скачиваю здесь же.<br>Если нужно что-то поменять —<br>оставляю правку, можно голосом.<br><br>Следующую версию снова смотрю сама.',875,'paper',42),
 head('Попробуй со своей задачей')+box('Вот задача, которую я делаю: [описать].<br>Вот пример нужного результата.<br><br>Разбей работу на понятные шаги.<br>Что из этого можно передать ИИ?<br>Если данных не хватает — спроси.',380,'paper',42)+box('Начни с одной небольшой задачи.<br>Первый результат всё равно проверь.',960,'lime',43),
 bg('IMG_2485.jpg',head('Хочешь разобрать свою задачу?')+box('Напиши мне «ХОЧУ» в директ.<br>Помогу понять, что из твоей работы<br>можно передать ИИ.',640,'lime',44)+box('Эту идею я наговорила голосом.<br>Слайды собраны с ИИ.',1050,'paper',35)),
]
if __name__=='__main__':B.render(D,P)
