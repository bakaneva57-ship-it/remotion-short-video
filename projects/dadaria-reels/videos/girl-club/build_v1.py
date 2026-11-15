"""«Клуб романтики» ч1 (ЮДЖИСИ): правка расшифровки, вставки (её новелла «Другими глазами» + библиотека), заголовок, акценты антиквой → montage.json и inserts.plan.json на её «Да»."""
import json
import shutil
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[4]
d = HOME / 'projects/dadaria-reels/media/clip-inserts/girl-club/01'
GAME = HOME / 'games/drugimi-glazami'
MJ = GAME / 'media/midjourney/raw'
VID = GAME / 'media/video'
LIB = HOME / 'engine/remotion/public/assets/library'
CI = HOME / 'projects/dadaria-reels/media/clip-inserts'
SHOT = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # снимок заставки игры

# --- расшифровка: имена сервисов и мусорные «а-а», «ии-и»
words_f = d / 'words.json'
if not (d / 'words.before-fix.json').exists():
    shutil.copy2(words_f, d / 'words.before-fix.json')
words = json.loads((d / 'words.before-fix.json').read_text())
FIX = {'клот': 'Claude', 'одинг,': 'Code,', 'клодкод,': 'Claude Code,', 'клодкод': 'Claude Code', 'т3': '3', 'миджорни': 'Midjourney',
       'магнифку,': 'Magnific,', 'хикфiлду,': 'Higgsfield,', 'вайп-фодерской': 'вайбкодерской', 'потреблятьи': 'потреблять',
       'нао': 'на', 'нео': 'не', 'вобще': 'вообще', 'иишка': 'ИИшка', 'Но,но': 'Но', 'ёё': '', 'Ии-и': 'И', 'а-а,': '', 'А-а,': '',
       '-э,': '', 'ч': 'что', 'п': '', 'невер': '', 'событи..': '', 'все-всю': 'всю', 'картино.': 'картинок.', 'ем': ''}
for w in words:
    t = w['text'].strip()
    if t in FIX:
        w['text'] = (' ' + FIX[t]) if FIX[t] else ''
words_f.write_text(json.dumps(words, ensure_ascii=False))

# --- вставки: (фраза, источник, место) — место L/R = верхние углы парой, F = на весь кадр (её новелла)
GAMEPNG = d / 'game-title.png'
if SHOT:
    shutil.copy2(SHOT, GAMEPNG)
P = [
    ('клуб романтики девочки', LIB / 'экран-приложения-сериалы/111-приложение-список-драм.mp4', 'L'),
    ('клуб романтики девочки', GAMEPNG, 'R'),
    ('которые шарят за франшизу', LIB / 'экран-приложения-сериалы/109-приложение-драма-бокс.mp4', 'L'),
    ('я очень залипала', LIB / 'жизнь-быт-путешествия/102-девушка-в-телефоне.mp4', 'R'),
    ('написать свой собственный сценарий', LIB / 'экран-чаты-соцсети/042-джемини-сценарий-текст.mp4', 'L'),
    ('это довольно сложно', CI / 'ultra-danang/01/px-confused.jpg', 'R'),
    ('выборочно избирают авторов', CI / 'tf-studio/01/px-business_meeting.jpg', 'L'),
    ('кусок пирога получишь', LIB / 'фото-деньги-оплаты/036.jpg', 'R'),
    ('гениального инструмента как Claude Code', LIB / 'экран-чаты-соцсети/092-рилс-про-клод-код.mp4', 'L'),
    ('свою собственную новеллу', MJ / 'Аня в кремовом вязаном свитере.png', 'R'),
    ('три месяца назад', CI / 'tf-studio/01/px-calendar_month.jpg', 'L'),
    ('знакомому программисту', CI / 'tf-studio/01/px-programmer_code_screen.jpg', 'R'),
    ('который делает мобильные игры', LIB / 'экран-приложения-сериалы/096-игра-доставщик-реклама.mp4', 'L'),
    ('полностью сама', CI / 'tf-studio/01/px-tired_woman_laptop.jpg', 'R'),
    ('визуальную новеллу конфликт', MJ / 'Ярость над смартфоном.png', 'L'),
    ('между парнем и девушкой', MJ / 'Обиженный взгляд девушки в вязаном свитере.png', 'R'),
    ('ведёт к расставанию', VID / 'v14-door-suitcase.mp4', 'F'),
    ('из любви от бога', CI / 'tf-studio/01/px-praying_hands.jpg', 'L'),
    ('как её видит девушка', MJ / 'Заплаканная девушка со смартфоном.png', 'L'),
    ('парень', MJ / 'Усталый мужчина с телефоном.png', 'R'),
    ('я дала запрос в Claude Code', LIB / 'экран-нейронки-процесс/094-переписка-с-нейронкой-тёмная.mp4', 'L'),
    ('сделала в Midjourney', LIB / 'экран-нейронки-процесс/105-ноут-генерация-портрета-крупно.mp4', 'R'),
    ('каких-то персонажей', MJ / 'u1485911215_full_body_portrait_of_a_27_year_old_woman_long_da_c514e2cd-571b-4d64-8186-42d600f5ee25_2.png', 'L'),
    ('да локации', MJ / 'u1485911215_empty_small_apartment_living_room_at_night_single_03680fd0-dd8a-4ff4-b781-2b31839df2fe_1.png', 'R'),
    ('дизайн-код ему', LIB / 'экран-нейронки-процесс/107-ноут-папка-персонажей-чат.mp4', 'L'),
    ('буквально в голосовом', LIB / 'экран-чаты-соцсети/059-телеграм-исходники-чат.mp4', 'R'),
    ('приостановила этот проект', CI / 'tf-studio/01/px-hourglass.jpg', 'L'),
    ('самый первый рендер', VID / 'v06-max-phone-light.mp4', 'F'),
    ('проектом монтажа автоматически', LIB / 'экран-монтаж-звук/006-капкат-таймлайн-широкий.mp4', 'L'),
    ('получилось пока что вот так вот', VID / 'v13-airport.mp4', 'F'),
    ('можно добавлять видео', VID / 'v03-balcony-hand.mp4', 'L'),
    ('платить за генерации', LIB / 'фото-деньги-оплаты/041.jpg', 'R'),
    ('потреблять чужие продукты', LIB / 'экран-приложения-сериалы/098-рилс-сериал-пара-кафе.mp4', 'L'),
    ('монетизировать их', CI / 'tf-studio/01/px-growth_chart.jpg', 'R'),
    ('прописать эти все ветки', CI / 'ugc-servis/01/px-code.jpg', 'L'),
    ('видеогенерации фотогенерации', VID / 'v05-tear.mp4', 'R'),
    ('к Magnific к Higgsfield', LIB / 'фото-логотипы-нейронок/239.jpg', 'L'),
    ('вайбкодерской пенсией', LIB / 'жизнь-работа-за-ноутом/061-бали-бассейн-ноут.mp4', 'R'),
    ('миллион-много денег', LIB / 'мультики-2д/004-симпсоны-деньги-пачки.mp4', 'L'),
    ('прикольные такие игры', GAMEPNG, 'R'),
    ('это невероятно', CI / 'tf-content/01/ch3-meme-monkey.mp4', 'L'),
    ('по шагам рассказала', CI / 'tf-yujisi-future/01/px-learning.jpg', 'R'),
    ('пишите комментарии', LIB / 'фото-комментарии-критика/549.jpg', 'L'),
]
stickers, items = [], []
for i, (phrase, src, slot) in enumerate(P, 1):
    if not src.is_file():
        print('нет файла, пропуск:', src)
        continue
    name = src.name if src.parent == d else f'g{i:02d}{src.suffix.lower()}'
    if src.parent != d:
        shutil.copy2(src, d / name)
    k = {'file': name, 'phrase': phrase, 'len': 3.4}
    k |= {'x': 0, 'y': 0, 'w': 1, 'full': True, 'len': 3.0} if slot == 'F' else {'x': 0.10 if slot == 'L' else 0.60, 'y': 0.145, 'w': 0.3}
    stickers.append(k)
    items.append({'id': f'gc1-{i:02d}', 'phrase': phrase, 'file': name, 'source': str(src.relative_to(HOME)),
                  'scene': ('её новелла «Другими глазами»' if GAME in src.parents else 'библиотека/сток'), 'verdict': '', 'own': ''})

m = json.loads((d / 'montage.json').read_text())
m |= {'stickers': stickers, 'title': 'свой *Клуб романтики*', 'title_sub': 'в 2026 году — без программиста', 'title_to': 3.6,
      'title_style': 'serif', 'cap_font': 'montserrat', 'music': None,
      'accents': [{'phrase': 'туда хрен попадёшь', 'text': 'Туда хрен попадёшь'},
                  {'phrase': 'сейчас я могу сделать это полностью сама', 'text': 'Полностью сама'},
                  {'phrase': 'с трёх сторон показать', 'text': 'Одна история — три взгляда'},
                  {'phrase': 'не только потреблять', 'text': 'Не только потреблять'},
                  {'phrase': 'и в том числе монетизировать', 'text': 'И монетизировать'},
                  {'phrase': 'ИИшка может это самостоятельно', 'text': 'ИИ сделает сам'},
                  {'phrase': 'это невероятно', 'text': 'Невероятно'}]}
(d / 'montage.json').write_text(json.dumps(m, ensure_ascii=False, indent=1))
(d / 'inserts.plan.json').write_text(json.dumps({'video': 'video:dadaria-reels/girl-club', 'made': '2026-11-15', 'version': 'ч1',
                                                  'items': items}, ensure_ascii=False, indent=1))
print(len(stickers), 'вставок')
