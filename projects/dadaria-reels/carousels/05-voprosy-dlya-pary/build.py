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
P=[
 ph('IMG_0325_night1118.jpg')+head('Как понять,<br>твой это человек<br>или нет?')+card('Я искала вопросы для знакомства.<br>Вот чего мне в них не хватало.',1080,'',42),
 '<img class="half05" style="top:0;object-position:50% 78%" src="../assets/laptop-search-0171.jpg"><img class="half05" style="top:675px;object-position:50% 55%" src="../assets/her-9429.jpg">'+head('Я начинала с вопросов')+card('Хотелось сначала понять, как человек<br>смотрит на жизнь. Искала вопросы<br>в интернете, а там сразу про секс.<br>Блин, давайте сначала о другом.',920,'',36),
 '<img class="bg05" style="object-position:62% 50%" src="../assets/chatgpt-laptop-0157.jpg">'+head('Потом спросила ChatGPT')+'<div class="chip05" data-block style="top:420px"><i></i>ChatGPT</div>'+card('Он тоже часто придумывал вопросы,<br>далёкие от реальной жизни.<br><br>А мне хотелось поговорить о том,<br>с чем мы правда столкнёмся.',840,'',42),
 head('Например, о таком')+q('Что ты делаешь, когда злишься<br>на близкого человека?',410)+q('Как бы ты предложил делить<br>общие расходы?',650)+q('Что тебе важно обсудить,<br>прежде чем съезжаться?',890)+card('Это примеры для разговора,<br>не психологический тест.',1130,'pink05',35),
 '<img class="bg05" style="object-position:63% 50%" src="../assets/sofa-couple-1114.jpg">'+head('И тут я подумала')+card('Год назад мы с парнем разбирали<br>такие карточки на диване. А что, если<br>Claude соберёт вопросы под тему<br>и упакует их в колоду?',340,'',38)+card('Такой игры у меня пока нет.<br>Это пример, что можно сделать самой.',1130,'pink05',35),
 head('Так делают MVP за вечер')+card('<b>1. Идея.</b> Опиши, для кого она<br>и в какой момент нужна.',375,'',42)+card('<b>2. Claude.</b> Попроси маленький<br>вариант: например, пять карточек.',610,'',42)+card('<b>3. Готово.</b> Проверь сама: что убрать,<br>что переписать, что работает.',845,'',42),
 head('Вот как поставить задачу')+card('«Хочу сделать пять карточек<br>для пары, которая собирается съехаться.<br><br>Темы: деньги, быт, личное пространство.<br>Предложи вопросы и коротко объясни,<br>зачем каждый из них обсуждать.<br><br>Если используешь книгу,<br>укажи название и место в тексте.<br>Не выдумывай источники».',370,'',40)+card('Источники и результат всё равно проверь.<br>Потом попробуй карточки в разговоре.',1075,'yellow05',38),
 '<img class="bg05" style="object-position:50% 20%" src="../assets/her-9624.jpg">'+card('Не получается?',745,'title05',60)+card('Напиши мне «ХОЧУ СВЯЗКУ» в директ.<br>Помогу собрать первую версию<br>твоей идеи с Claude.',885,'',40)+card('Карусель сделала нейронка.<br>Я наговорила её голосом.',1125,'pink05',34),
]
if __name__=='__main__':B.render(D,P)
