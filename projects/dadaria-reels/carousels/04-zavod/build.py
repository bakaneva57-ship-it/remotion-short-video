#!/usr/bin/env python3
"""Карусель 04 «Завод»: типы слайдов рефа Brave&Safe (bravesafe.py), фото ТОЛЬКО из media/photo-pool/ (18.11)."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bravesafe import *
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
P=[hook(F+'IMG_3749.jpg',['Я собрала себе Студию.<br>Часть работы в ней<br>делает Claude.','Вот кто в ней живёт'],top=130),
 named(F+'IMG_0064.jpg','Продюсер','Я хотела снять один ролик.<br>Он спросил, что я продаю,<br>кому и зачем.'),
 named(F+'IMG_7689.jpg','Монтажёр','Я говорю: сделай как в рефе.<br>Мы месяц учились понимать<br>это одинаково.'),
 split(F+'IMG_4877.jpg',F+'IMG_2416.jpg','85','Проверяющий','«Собрал» ещё не значит «сделал».<br>Он возвращает работу,<br>пока балл меньше 85.',top_pos='50% 50%',bg='linear-gradient(145deg,#27c26a,#0c5a30)'),
 named(F+'IMG_7756.jpg','Я','Я выбираю, о чём рассказывать.<br>Смотрю результат<br>и говорю, что исправить.',cap_top=1010),
 final(F+'IMG_8980.jpg','Хочешь собрать систему под свои задачи?<br>Напиши мне, разберёмся, с чего начать.','С','Студия',cap_top=840)]
if __name__=='__main__':render(D,P)
