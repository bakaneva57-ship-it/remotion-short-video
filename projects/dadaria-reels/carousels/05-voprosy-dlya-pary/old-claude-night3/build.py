#!/usr/bin/env python3
"""05: личная история поиска вопросов, затем честный пример будущего мини-продукта."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
B.CSS+="""
html,body{background:#f5eaf0;color:#24222a}
.bg05{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}
.card05{position:absolute;left:64px;width:952px;padding:30px 34px;background:rgba(255,255,255,.97);color:#24222a;border-radius:20px;font-size:42px;line-height:1.28}
.title05{font:italic 66px/1.12 Georgia,serif;letter-spacing:-1px}
.pink05{background:#fce2ee}
.yellow05{background:#fff0a5}
.question05{position:absolute;left:64px;width:952px;background:white;color:#24222a;border-radius:20px;padding:30px 34px;font-size:43px;line-height:1.25;border-left:12px solid #e8a9c3}
.step05{font-weight:600}
.small05{font-size:35px}
.half05{position:absolute;left:0;width:1080px;height:675px;object-fit:cover}
.chip05{position:absolute;left:64px;display:flex;align-items:center;gap:14px;padding:16px 28px;border-radius:40px;background:#fff;color:#24222a;font:600 38px/1 -apple-system,"SF Pro Text",Helvetica,sans-serif;box-shadow:0 4px 18px rgba(0,0,0,.18)}
.chip05 i{display:block;width:30px;height:30px;border-radius:50%;background:#10a37f}
"""
def ph(f):return f'<img class="bg05" src="{F+f}">'
def card(t,top,kind='',size=42):
 tag='h1' if kind=='title05' else 'div'
 return f'<{tag} class="card05 {kind}" data-block style="top:{top}px;font-size:{size}px">{t}</{tag}>'
def head(t):return card(t,175,'title05',66)
def q(t,top):return f'<div class="question05" data-block style="top:{top}px">{t}</div>'
SEX='<span style="filter:blur(9px)">секс</span>'
# Триггеры (список: knowledge/research/2026-11-18-триггеры-каруселей.md)
P=[
 # 1: узнавание себя + информационный разрыв
 ph('IMG_0325_night1118.jpg')+head('Как понять,<br>твой это человек<br>или нет?')+card('Какие вопросы задать,<br>чтобы это узнать?',1080,'',44),
 # 2: страх зря потратить время
 '<img class="bg05" style="object-position:50% 50%" src="../assets/crowd-laptop-0155.jpg">'+head('Не трать время')+card('Я общаюсь с большим количеством людей.<br>Нет смысла продолжать общение<br>в романтическом контексте, пока ты<br>не узнала ответы на эти вопросы.',760,'',40),
 # 3: информационный разрыв
 ph('IMG_1160.jpg')+head('Что за вопросы?<br>Где их искать?')+card('Именно это я и пыталась понять:<br>какие вопросы правда нужны<br>и где такие найти.',900,'yellow05',44),
 # 4: крик души + неловкость
 '<img class="bg05" style="object-position:50% 60%" src="../assets/laptop-search-0171.jpg">'+head('Ищу в интернете')+card('Там сразу странные вопросы про '+SEX+'.<br>Я не хочу такое спрашивать<br>у человека, которого не знаю.',900,'',38),
 # 5: раздражение от плохого решения
 '<img class="bg05" style="object-position:62% 50%" src="../assets/chatgpt-laptop-0157.jpg">'+head('А карточки из рекламы?')+card('Мне такие присылали. Хреновые:<br>человек странный, вопросы странные,<br>не те, что я хочу.',480,'',40)+card('Заранее не видно, что внутри.<br>С тем же успехом можно<br>просто поболтать о том о сём.',800,'pink05',40),
 # 6: несправедливость усилий
 '<img class="bg05" style="object-position:63% 50%" src="../assets/sofa-couple-1114.jpg">'+head('Такой игры<br>у меня не было')+card('Собрать самой нереально: тратить время,<br>перерыть документацию, книги,<br>опыт других людей, Твиттер.<br>Огромная аналитическая работа.',620,'',38),
 # 7: облегчение + конкретность
 head('Теперь это делает Claude')+card('<b>1.</b> Попроси Claude провести<br>исследование.',400,'',42)+card('<b>2.</b> Упакуй результаты: скажи, что хочешь<br>видеть, какой интерфейс, загрузи<br>примеры с Pinterest.',620,'',40)+card('<b>3.</b> Попроси собрать.',890,'',42)+card('Так получается базовый MVP за вечер.',1060,'yellow05',38),
 # 8: принадлежность и личное тепло
 '<img class="bg05" style="object-position:50% 20%" src="../assets/her-9624.jpg">'+card('Есть идея, но<br>не знаешь, с чего начать?',690,'title05',54)+card('Напиши мне «ХОЧУ СВЯЗКУ» в директ.<br>Помогу собрать первую версию с Claude.',900,'',38)+card('Карусель сделала нейронка.<br>Я наговорила её голосом.',1125,'pink05',34),
]
if __name__=='__main__':B.render(D,P)
