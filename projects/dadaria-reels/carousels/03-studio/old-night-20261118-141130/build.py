#!/usr/bin/env python3
"""03: её история и понятный переход к ИИ-помощнику; заголовки ниже, без обещания готового Telegram-поста."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
B.CSS+='''
.hook{left:70px;right:70px;font-size:55px;line-height:1.1}
.name{top:175px;left:70px;right:70px;font-size:76px;line-height:1.12}
.cap{left:65px;right:65px;padding:0;font-size:42px;line-height:1.23}
.lab{left:65px;right:65px;font-size:34px;line-height:38px}
'''
P=[
 B.hook(F+'IMG_0353.jpg',['Партнёр мог просто<br>не выйти на связь.','Теперь часть работы<br>я передаю ИИ.<br>Расскажу, почему.'],top=200),
 B.named(F+'IMG_1160.jpg','Команда','У меня был интенсив и команда.<br>Клиенты писали с проблемами,<br>потому что команда не справлялась.',cap_top=1000),
 B.named(F+'IMG_2278.jpg','Партнёр','Он мог просто пропасть.<br>Потом писал: «Всё нормально».<br>А потом ещё и кинул меня на деньги.',cap_top=1000),
 B.named(F+'IMG_0520.jpg','Мне было важно','Понимать, что происходит с проектом.<br>Что уже сделали, где нужна я?<br>Я хотела быть на пульсе.',cap_top=1000),
 B.named(F+'IMG_3880.jpg','Сейчас помогает Claude','Это ИИ-помощник. Я отдаю ему задачи:<br>собрать план, подготовить ролик,<br>внести правки. Смотрю результат<br>и говорю, что поменять.',cap_top=950),
 B.split(F+'IMG_9192.jpg',F+'IMG_0654.jpg','С','Студия','Я собрала себе удобный интерфейс.<br>Здесь ролики, версии и мои правки.<br>Вижу, что готово и что ещё доделать.',top_pos='50% 70%',bot_pos='50% 60%').replace('top:752px','top:775px').replace('class="lab"','class="lab" ').replace('top:1000px','top:1000px'),
 B.final(F+'IMG_2485.jpg','Как настроить агента<br>под свои задачи?<br>Буду рассказывать в Telegram.','Т','Telegram',cap_top=820),
]
# Слайд 6: подпись под иконкой, финальный — в нижнем безопасном поле.
P[5]=P[5].replace('class="lab"  style="top:775px"','class="lab" style="top:775px!important"')
if __name__=='__main__':B.render(D,P)
