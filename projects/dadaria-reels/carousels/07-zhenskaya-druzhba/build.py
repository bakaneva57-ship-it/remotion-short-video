#!/usr/bin/env python3
"""Карусель 07 после уточнения автора о женской дружбе."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
from heardlib import build, ph
from approved_layout import palette, slide
from story_layout import story

palette('#fbf6ee', '#efe5d9', '#815332', '#ffdbad')
FRIENDS = D / 'src/gallery-friends-1119'
STORY_PHOTOS = D / 'src/story-1119'


def shared(name, position='50% 48%'):
    return ph((FRIENDS / name).as_uri(), position)


items = [
    (story(shared('after-talk.jpg', '50% 42%'),
           'Глубокие отношения <em>не обязательно с парнем</em>',
           [], order='cover'), 'Хук'),
    (story(ph('IMG_0296.jpg', '50% 35%', pool=False), 'Я долго ждала понимания от парня',
           ['Мне хотелось, чтобы он проводил со мной больше времени и относился ко мне с заботой.']), 'Актуализация проблемы'),
    (story(ph('gallery-1119/IMG_5870.jpg', '50% 35%'), 'Раньше я считала себя пацанкой',
           ['Мне казалось, что с девчонками неинтересно. Я чаще общалась с парнями.'], order='bottom'), 'Ситуация'),
    (story(shared('together.jpg', '50% 38%'), 'Я пошла на женские лекции',
           ['Стала больше общаться с девчонками и заметила, как легко нам бывает понимать друг друга.']), 'Поворот'),
    (story(ph((STORY_PHOTOS / 'friends-indoors.jpg').as_uri(), '50% 62%'), 'С ними я могу говорить об отношениях',
           ['Я могу рассказать, что чувствую. Мне не нужно долго объяснять, <em>почему меня это задело</em>. Вот такой заботы мне и хотелось.'], order='bottom'), 'Результат'),
    (story(ph((STORY_PHOTOS / 'walking.jpg').as_uri(), '50% 45%'), 'Я хотела, чтобы со мной поговорили по-доброму',
           ['Долгое время я пыталась добиться такого разговора с парнем.']), 'Что было важно'),
    (story(ph('gallery-1119/IMG_6021.jpg', '50% 34%'), 'Кажется, я сама себя тоже не учитывала',
           ['Мне тоже хочется любви, внимания и заботы. Плохое отношение терпеть я не должна.']), 'Что заметила в себе'),
    (slide(ph((D / 'src/IMG_0324.jpg').as_uri(), '50% 58%'), 'Но мы часто говорим и с Claude Code',
           ['Это привычно и удобно. Но для меня ответы всё-таки в людях.',
            'В людях Бог, а в нейронках его нет.'], logo=True), 'Почему важен живой разговор'),
    (story(shared('park-meeting.jpg', '50% 58%'), 'Я хочу чаще видеться с подругами',
           ['Мне самой проще, когда у встречи сразу есть время и место.'], order='bottom'), 'Как применить тебе'),
    (story(ph((STORY_PHOTOS / 'warm-portrait.jpg').as_uri(), '50% 32%'), 'С кем ты давно не виделась?',
           ['Предложи ей день, когда вы могли бы встретиться.']), 'Призыв к действию'),
]

if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D, items, __doc__)
