#!/usr/bin/env python3
"""Карусель 04 «Завод»: раскладка Brave&Safe (bravesafe.py), фото src2/ + скрины Студии."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bravesafe import *
D=Path(__file__).resolve().parent
def shot(role,paras,img):  # скрин Студии на чёрном
    return f'<div class="name">{role}</div><div class="hook" style="top:210px;font-size:46px;line-height:44px"><p>'+'</p><p>'.join(paras)+f'</p></div><img class="scr" style="left:90px;top:600px;width:900px" src="../assets/{img}">'
P=[hook('../src2/9622.jpg',['Я собрала себе команду.<br>Она не устаёт<br>и не обижается.','Вот кто в ней живёт'],top=1020),
 shot('Продюсер',['Я хотела снять один ролик.<br>Он спросил, что я продаю,<br>кому и зачем.'],'plan.jpg'),
 shot('Монтажёр',['Я говорю: сделай как в рефе.<br>Мы месяц учились понимать<br>это одинаково.'],'studio.jpg'),
 shot('Проверяющий',['«Собрал» ещё не значит «сделал».<br>Он возвращает работу,<br>пока балл меньше 85.'],'ready.jpg'),
 named('../src2/9623.jpg','Я','Вкус, решения, тема, стиль<br>пока мои. Команда виртуальная,<br>смысл настоящий.'),
 shot('Итог',['За месяц: Студия, три роли,<br>первые ролики.<br>Хочешь так же? Напиши.'],'car.jpg')]
if __name__=='__main__':render(D,P)
