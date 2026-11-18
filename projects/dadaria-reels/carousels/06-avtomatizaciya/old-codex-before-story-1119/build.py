#!/usr/bin/env python3
"""06, пересборка 19.11 по HEARD.md и шаблону структуры. Формулировки её голосового (source.json), без кадров из видео; автоматизация = ноутбук."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
from heardlib import build, grid, ph
from approved_layout import comparison, palette, screen, slide
palette('#f5f7fc', '#e5eaf3', '#324e91', '#bcd4ff')
from heardlib import B
B.CSS += """
.story-page:has(.wide-scene){justify-content:flex-end;isolation:isolate}
.story-page .wide-scene{position:absolute;inset:0;width:100%;height:100%;z-index:-1;border-radius:0}
.wide-scene img{filter:blur(20px) brightness(.66);transform:scale(1.06)}
.story-page:has(.wide-scene) .tb h2{color:white}
"""
EVIDENCE = D.parent / '04-zavod/src/evidence-1118'
GALLERY = D / 'src/gallery-1119'
FEED = '<div class="visual sample"><div class="bubble" data-block>Иллюстрация: одинаковые советы в ленте</div>' + ('<div class="bubble">5 советов для роста</div>' * 3) + '</div>'
BA = comparison(D / 'src/before-0171.jpg', EVIDENCE / '06-ready.png')
items=[
 (slide(ph('../selfies-1118/jpg/IMG_0078.jpg','50% 35%'),'Я всегда хейтила автоматизацию',['Казалось, что всё будет шаблонно, как у всех. <em>Одинаковый контент меня бесит.</em>'],cover=True),'Хук'),
 (slide(FEED, 'Десять аккаунтов, будто их ведёт один автор',['Видишь такую ленту и листаешь дальше: глаз не за что зацепить. Это баннерная слепота.']),'Актуализация проблемы'),
 (slide(grid([((GALLERY / 'day-outside.jpg').as_uri(),'50% 36%'),('IMG_7942.jpg','50% 55%')]),'С детства тянуло к уникальному',['Мне хотелось пробивать баннерную слепоту, а не быть ещё одним одинаковым аккаунтом.']),'Ситуация: откуда это у меня'),
 (slide(ph((GALLERY / 'work-table.jpg').as_uri(),'50% 65%'),'Моя боль была с монтажом',['Я люблю монтировать. Но контента нужно много, а форматы получаются не всегда.']),'Что болело'),
 (slide(ph('IMG_2416.jpg','50% 45%'),'С монтажёрами тоже непросто',['Одна ушла в декрет, и пришлось искать выход. Снова искать человека, объяснять с нуля и ждать.']),'Почему прежний путь не подходит'),
 (slide(ph('../selfies-1118/jpg/IMG_9619.jpg','50% 42%'),'Обновились нейронки. Мне стало интересно',['Я зашла посмотреть, что они теперь умеют, и поняла: <em>сама по себе нейронка ничего не сделает.</em>'],logo=True),'Поворот: идея'),
 (slide(grid([((GALLERY / 'glasses.jpg').as_uri(),'50% 41%'),('IMG_2278.jpg','50% 58%')]),'Нужен человек, который объясняет задачу',['Я объясняю, что хочу, смотрю результат и прошу переделать. Теперь я тот, кто <em>управляет системой</em>.']),'Почему нужен человек'),
 (slide(BA,'До и после',['<b>До:</b> монтирую руками или жду монтажёра.','<b>После:</b> я менеджер системы. Говорю, что хочу, а Claude и нейронки собирают ролик в моей Студии.'],logo=True),'До и после'),
 (slide(screen(EVIDENCE / '05-feedback.png'),'Как это выглядит у меня',['Объясняю задачу голосом, смотрю версию и говорю, что поправить.','Блендер раньше был только для тех, кто в нём умеет. Теперь я описываю, Claude собирает.']),'Как это выглядит'),
 (slide(ph('IMG_8980.jpg','50% 48%').replace('class="zone"', 'class="zone wide-scene"'),'Всё идёт к автоматизации',['Профессии рано или поздно уйдут. Менять нужно инструменты: монтажёр с автомонтажом даёт больший объём за те же деньги.','Как думаешь, куда мы идём?']),'Вывод'),
 (slide(ph((GALLERY / 'winter.jpg').as_uri(),'50% 34%'),'Хочешь такую же студию?',['Напиши в директ <em>«СТУДИЯ»</em>, расскажу, как собрать под твои задачи.','Эту карусель я наговорила голосом, дальше собрал ИИ.']),'Призыв к действию'),
]
if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
