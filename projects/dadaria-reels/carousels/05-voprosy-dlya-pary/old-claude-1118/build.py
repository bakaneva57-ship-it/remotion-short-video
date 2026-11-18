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
"""
def ph(f):return f'<img class="bg05" src="{F+f}">'
def card(t,top,kind='',size=42):
 tag='h1' if kind=='title05' else 'div'
 return f'<{tag} class="card05 {kind}" data-block style="top:{top}px;font-size:{size}px">{t}</{tag}>'
def head(t):return card(t,175,'title05',66)
def q(t,top):return f'<div class="question05" data-block style="top:{top}px">{t}</div>'
P=[
 ph('IMG_0325_night1118.jpg')+head('Как понять,<br>твой это человек<br>или нет?')+card('Я искала вопросы для знакомства.<br>И вот чего мне в них не хватало.',1080,'',42),
 ph('IMG_4414.jpg')+head('Я начинала с вопросов')+card('Когда знакомилась с человеком,<br>мне хотелось сначала понять,<br>как он вообще смотрит на жизнь.<br><br>Искала вопросы в интернете.<br>А там сразу про секс.<br>Блин, давайте сначала о другом.',825,'',40),
 ph('IMG_0014_work1515.jpg')+head('Потом спросила ChatGPT')+card('Он тоже часто придумывал вопросы,<br>которые вообще не соотносились<br>с реальной жизнью.<br><br>Мне хотелось поговорить о том,<br>с чем мы правда столкнёмся.',840,'',42),
 head('Например, о таком')+q('Что ты делаешь, когда злишься<br>на близкого человека?',410)+q('Как бы ты предложил делить<br>общие расходы?',650)+q('Что тебе важно обсудить,<br>прежде чем съезжаться?',890)+card('Это примеры для разговора,<br>не психологический тест.',1130,'pink05',35),
 head('И тут я подумала')+card('Можно же поручить агенту<br>собрать материалы об отношениях,<br>выбрать вопросы под конкретную тему<br>и упаковать их в карточки.',390,'',43)+card('У меня пока нет такой игры.<br>Это пример того, какой мини-продукт<br>можно собрать с ИИ под свою задачу.',790,'pink05',42),
 head('С чего начать свою версию')+card('<b>1. Опиши ситуацию</b><br>Кому и в какой момент нужен продукт?',375,'',42)+card('<b>2. Попроси маленький вариант</b><br>Например, пять карточек для разговора.',610,'',42)+card('<b>3. Проверь сама</b><br>Есть ли смысл в вопросах?<br>Что хочется убрать или переписать?',845,'',42),
 head('Вот как поставить задачу')+card('«Хочу сделать пять карточек<br>для пары, которая собирается съехаться.<br><br>Темы: деньги, быт, личное пространство.<br>Предложи вопросы и коротко объясни,<br>зачем каждый из них обсуждать.<br><br>Если используешь книгу,<br>укажи название и место в тексте.<br>Не выдумывай источники».',370,'',40)+card('Источники и результат всё равно проверь.<br>Потом попробуй карточки в разговоре.',1075,'yellow05',38),
 ph('IMG_7851.jpg')+head('Хочешь попробовать<br>со своей идеей?')+card('Пиши «ХОЧУ» в директ.<br>Помогу разобраться, как собрать<br>первую версию с ИИ.',830,'',44)+card('Эту идею я наговорила голосом.<br>Слайды собраны с ИИ.',1120,'pink05',35),
]
if __name__=='__main__':B.render(D,P)
