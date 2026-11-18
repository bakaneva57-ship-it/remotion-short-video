#!/usr/bin/env python3
"""05: личная история поиска вопросов, затем честный пример будущего мини-продукта."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bravesafe as B
D=Path(__file__).resolve().parent
F='../../../media/photo-pool/'
B.CSS+="""
.ui05{position:absolute;inset:0;background:linear-gradient(160deg,#fbe6ef,#f2dcfa 60%,#e4e9ff)}
.bub05{position:absolute;width:640px;padding:30px 34px;border-radius:30px;font-size:40px;line-height:1.25;color:#24222a;background:#fff}
.him05{left:64px;top:420px;border-bottom-left-radius:6px;background:#dfe8ff}
.her05{right:64px;top:590px;width:560px;border-bottom-right-radius:6px;background:#ffd9e8}
.trio05{position:absolute;left:90px;top:730px;width:900px;height:420px}
.claude05{display:none;position:absolute;left:440px;top:650px;width:200px;height:200px;border-radius:50%;background:#d97757;color:#fff;display:flex;align-items:center;justify-content:center;font:italic 120px Georgia,serif;box-shadow:0 8px 30px rgba(0,0,0,.2)}
.lab05{position:absolute;left:64px;right:64px;top:1130px;text-align:center;font-size:44px;line-height:1.25;color:#24222a;font-weight:600}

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
SEX='<span data-qa-blur style="filter:blur(9px)">секс</span>'
# Триггеры (список: knowledge/research/2026-11-18-триггеры-каруселей.md)
P=[
 # 1: хук: узнавание + способ (research/2026-11-19-хуки.md, вариант 1)
 '<img class="bg05" style="object-position:50% 30%" src="../assets/her-vid-03.jpg">'+card('Как понять, ваш ли это человек?<br>Я нашла способ с Claude',175,'title05',58),
 # 2: крик души от первого лица (её слова)
 ph('IMG_0325_night1118.jpg')+card('Я общаюсь с большим количеством людей и не понимаю, мой ли это человек',175,'title05',52)+card('Какие вопросы задать,<br>чтобы это узнать?',1080,'',44),
 # 3: страх зря потратить время
 '<img class="bg05" style="object-position:50% 30%" src="../assets/her-vid-25.jpg">'+head('Время уходит впустую')+card('Нет смысла продолжать общение<br>в романтике, пока не знаешь ответы<br>на пару важных вопросов.',980,'',40),
 # 4: информационный разрыв
 '<img class="bg05" style="object-position:12% 100%;transform:scale(1.6);transform-origin:15% 100%" src="../assets/crowd-laptop-0155.jpg">'+head('Что за вопросы?<br>Где их искать?')+card('Начала искать сама.',1100,'yellow05',44),
 # 5: неловкость
 '<img class="bg05" style="object-position:50% 60%" src="../assets/laptop-search-0171.jpg">'+head('Гуглю вопросы,<br>а там...')+card('Сразу странные вопросы про '+SEX+'.<br>Я не хочу такое спрашивать<br>у человека, которого не знаю.',900,'',38),
 # 6: раздражение от плохого решения
 '<img class="bg05" src="../assets/IMG_4877.jpg">'+head('А карточки из рекламы?')+card('Мне такие присылали. Вопросы странные,<br>не те, что я хочу.',480,'',40)+card('Заранее не видно, что внутри.<br>С тем же успехом можно<br>просто поболтать о том о сём.',800,'pink05',40),
 # 7: несправедливость усилий
 '<img class="bg05" style="object-position:62% 50%" src="../assets/chatgpt-laptop-0157.jpg">'+head('Такой игры<br>у меня не было')+card('Собрать самой нереально: время,<br>документация, книги, опыт других людей,<br>Твиттер. Огромная аналитическая работа.',620,'',38),
 # 8: поворот, идея (она)
 '<img class="bg05" style="object-position:50% 30%" src="../assets/her-vid-13.jpg">'+head('И тут я подумала')+card('А что, если такую игру<br>соберёт Claude, ровно под меня?<br>Пока это идея, не готовый сервис.',840,'yellow05',40),
 # 9: образ: Claude третий в споре (рисованный слайд)
 '<div class="ui05"></div>'+head('Ссора? Оба грузят свою версию')+'<div class="bub05 him05" data-block>Он: я просто устал,<br>а она сразу обижается</div><div class="bub05 her05" data-block>Она: он не слышит,<br>что мне важно</div><svg class="trio05" viewBox="0 0 900 420" xmlns="http://www.w3.org/2000/svg"><g><circle cx="150" cy="130" r="58" fill="#7d96e8"/><path d="M60 400c0-110 40-180 90-180s90 70 90 180z" fill="#7d96e8"/><circle cx="130" cy="122" r="7" fill="#24222a"/><circle cx="172" cy="122" r="7" fill="#24222a"/><path d="M128 152q22 -12 44 0" stroke="#24222a" stroke-width="6" fill="none" stroke-linecap="round"/></g><g><circle cx="750" cy="130" r="58" fill="#f08cb5"/><path d="M660 400c0-110 40-180 90-180s90 70 90 180z" fill="#f08cb5"/><circle cx="730" cy="122" r="7" fill="#24222a"/><circle cx="772" cy="122" r="7" fill="#24222a"/><path d="M728 160q22 12 44 0" stroke="#24222a" stroke-width="6" fill="none" stroke-linecap="round"/></g><g><path d="M450 40l26 52 58-10-30 50 48 36-58 8 4 58-48-34-48 34 4-58-58-8 48-36-30-50 58 10z" fill="#d97757"/><circle cx="425" cy="150" r="9" fill="#24222a"/><circle cx="475" cy="150" r="9" fill="#24222a"/><path d="M425 182q25 22 50 0" stroke="#24222a" stroke-width="7" fill="none" stroke-linecap="round"/></g></svg><div class="lab05" data-block>Claude слушает обоих<br>и рассуждает третьим</div>',
 # 10: что он выдаёт (честно: пример)
 '<div class="ui05"></div>'+head('Что скажет Claude')+card('Вы оба хотите, чтобы вас услышали,<br>но спорите про разное: он про усталость,<br>она про внимание. Вот вопрос,<br>который вы не задали друг другу.',420,'',44)+'<svg class="trio05" viewBox="0 0 900 420" xmlns="http://www.w3.org/2000/svg"><g><circle cx="150" cy="130" r="58" fill="#7d96e8"/><path d="M60 400c0-110 40-180 90-180s90 70 90 180z" fill="#7d96e8"/><circle cx="130" cy="122" r="7" fill="#24222a"/><circle cx="172" cy="122" r="7" fill="#24222a"/><path d="M128 152q22 -12 44 0" stroke="#24222a" stroke-width="6" fill="none" stroke-linecap="round"/></g><g><circle cx="750" cy="130" r="58" fill="#f08cb5"/><path d="M660 400c0-110 40-180 90-180s90 70 90 180z" fill="#f08cb5"/><circle cx="730" cy="122" r="7" fill="#24222a"/><circle cx="772" cy="122" r="7" fill="#24222a"/><path d="M728 160q22 12 44 0" stroke="#24222a" stroke-width="6" fill="none" stroke-linecap="round"/></g><g><path d="M450 40l26 52 58-10-30 50 48 36-58 8 4 58-48-34-48 34 4-58-58-8 48-36-30-50 58 10z" fill="#d97757"/><circle cx="425" cy="150" r="9" fill="#24222a"/><circle cx="475" cy="150" r="9" fill="#24222a"/><path d="M425 182q25 22 50 0" stroke="#24222a" stroke-width="7" fill="none" stroke-linecap="round"/></g></svg>'+card('Пример, чтобы было понятно.<br>Настоящих разборов пока нет.',1090,'pink05',36),
 # 11: честность: не «точно», а видно, как думает человек
 '<img class="bg05" style="object-position:50% 30%" src="../assets/her-vid-09.jpg">'+head('Точно предсказать нельзя')+card('Зато сразу видно, как человек думает<br>и совпадаете ли вы в важном.<br>Это можно понять до романтики.',860,'',40),
 # 12: механика 1-2-3
 '<img class="bg05" style="object-position:50% 50%" src="../assets/IMG_5838_night1118.jpg">'+head('Как это собрать за вечер')+card('<b>1.</b> Прошу Claude провести исследование:<br>какие вопросы реально сближают.',380,'',40)+card('<b>2.</b> Прошу упаковать результаты, говорю,<br>какой хочу интерфейс, грузлю примеры<br>с Pinterest.'.replace('грузлю','грузу'),600,'',38)+card('<b>3.</b> Прошу собрать.<br>Базовый MVP получается за вечер.',900,'yellow05',40),
 # 13: призыв + признание
 '<img class="bg05" style="object-position:50% 25%" src="../assets/her-vid-23.jpg">'+card('Есть идея, но не знаешь,<br>с чего начать?',175,'title05',52)+card('Напиши «СТУДИЯ» в директ, помогу<br>собрать первую версию с Claude.<br><span class="small05">Карусель сделала нейронка, я наговорила голосом.</span>',900,'',38),
]
if __name__=='__main__':B.render(D,P)
