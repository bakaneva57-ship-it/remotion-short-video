"""«Очки» ч1 (ЮДЖИСИ, фаст-монтаж 17.11): ochki-parni и ochki-danang — цензура, вставки (сток Pixabay 17.11 + наши), заголовок, акценты → montage.json; вставки ставит Claude сам.
Запуск: python3 build_v1.py <ochki-parni|ochki-danang> <папка превью A> <папка превью B>"""
import json, re, shutil, sys
from pathlib import Path
HOME = Path(__file__).resolve().parents[4]
CI = HOME / 'projects/dadaria-reels/media/clip-inserts'
name, PA, PB = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
d = CI / name / '01'
def pick(P):
    g = {}
    for f in sorted(P.glob('*.jpg')): g.setdefault(int(f.name.split('-')[0]), []).append(f)
    return lambda r, c: g[r][c]
A, B = pick(PA), pick(PB)
def C(f): return next(CI.glob(f'*/01/{f}'))
CENSOR = [(r'пизд', 'п*зд'), (r'хуй', 'х*й'), (r'хуя', 'х*я'), (r'хуе', 'х*е'), (r'бляд', 'бл*д')]
FIX = {'лидерств': '', 'хмм': '', 'реа...': '', 'Н': 'Но', 'Т': 'Ты', 'вотот': 'вот', 'стра...': '', 'даннаанге': 'Дананге', 'дананге,': 'Дананге,', 'бале,': 'Бали,', 'вьетнам,': 'Вьетнам,'}
wf = d / 'words.json'
if not (d / 'words.before-fix.json').exists(): shutil.copy2(wf, d / 'words.before-fix.json')
words = json.loads((d / 'words.before-fix.json').read_text())
for w in words:
    t = FIX.get(w['text'].strip(), w['text'].strip())
    for a, b in CENSOR: t = re.sub(a, b, t, flags=re.I)
    w['text'] = (' ' + t) if t else ''
wf.write_text(json.dumps(words, ensure_ascii=False))
CFG = {
 'ochki-parni': dict(title='не умею *сопротивляться* парням', sub='и почему они все потеряшки', P=[
  ('сопротивляться парням', A(1, 1)), ('если мне нравится парень', A(1, 5)), ('всё что он не скажет', A(4, 6)), ('моим личным границам', A(15, 0)),
  ('обмягший листок', A(2, 2)), ('да давай да давай', A(1, 3)), ('как пойти против этого', A(6, 3)), ('не понимаю', C('px-confused.jpg')),
  ('власть человеку', A(4, 7)), ('привести нас не туда', A(6, 0)), ('не очень безопасно', A(6, 7)), ('идти за человеком', A(7, 1)),
  ('в правильное направление', A(9, 4)), ('потому что он', A(9, 7)), ('все потеряшки', A(8, 3)), ('ни один не знает куда', A(14, 6)),
  ('вера в бога', A(11, 6)), ('ищи парня в церкви', A(10, 1)), ('женское проклятие', A(2, 0)), ('про семью', C('px-kids.jpg')),
  ('эмоционально бросают', A(12, 6)), ('быть жертвой', A(12, 2)), ('все эти расставания', A(12, 0)), ('буду общаться с девочками', A(13, 0)),
  ('что думаете по этому поводу', A(14, 4))],
  accents=[('все потеряшки', 'Все потеряшки'), ('ищи парня в церкви', 'Ищи парня в церкви'), ('женское проклятие', 'Женское проклятие'), ('обмягший листок', 'Обмякший листок')]),
 'ochki-danang': dict(title='случайно оказалась в *Дананге*', sub='что эмиграция делает с тобой', P=[
  ('в незнакомой стране', B(11, 1)), ('моя соседка', B(5, 7)), ('отменила билет', B(3, 2)), ('Вьетнам', C('px-danang.jpg')),
  ('сняла здесь квартиру', B(4, 6)), ('встретила человека', A(1, 6)), ('о боге о церкви', B(6, 4)), ('романтическая история', A(1, 5)),
  ('скоропостижно закончилась', A(12, 0)), ('собирать здесь комьюнити', B(13, 4)), ('собирать игры', B(7, 2)), ('хожу в церковь', B(6, 0)),
  ('подкасты начала здесь писать', B(8, 4)), ('вайб-коди', B(9, 3)), ('божий план', A(11, 4)), ('эта эмиграция', B(11, 0)),
  ('всё равно никто', B(10, 0)), ('самому всё строить', C('px-stairs.jpg')), ('делает больно', A(12, 3)), ('попробуем ещё раз', C('px-running.jpg')),
  ('чужой незнакомой стране', B(12, 2)), ('проживаешь одиночество', B(10, 6)), ('все друзья на Бали', C('px-bali.jpg')), ('скоро улетаю', C('px-takeoff.jpg')),
  ('понять азиатов', B(12, 6)), ('строить свои диаспоры', B(13, 6)), ('вместе жить тусить', B(13, 3)), ('любить друг друга', B(14, 0)),
  ('идеальных людей', C('px-masks.jpg')), ('вести блог', B(15, 4)), ('подписывайтесь', B(16, 2)), ('В комментариях', B(16, 6))],
  accents=[('божий план', 'Божий план'), ('эта эмиграция', 'Эмиграция'), ('всё равно никто', 'Всё равно никто'), ('попробуем ещё раз', 'Попробуем ещё раз')]),
}[name]
stickers, items = [], []
for i, (ph, src) in enumerate(CFG['P'], 1):
    fn = f'g{i:02d}{src.suffix.lower()}'; shutil.copy2(src, d / fn)
    stickers.append({'file': fn, 'phrase': ph, 'len': 3.4, 'x': 0.10 if i % 2 else 0.60, 'y': 0.085, 'w': 0.3})
    items.append({'id': f'{name}-1-{i:02d}', 'phrase': ph, 'file': fn, 'source': src.name, 'scene': 'сток/наши', 'verdict': 'yes', 'own': 'поставил Claude сам (её решение 15.11)'})
m = json.loads((d / 'montage.json').read_text())
m |= {'stickers': stickers, 'title': CFG['title'], 'title_sub': CFG['sub'], 'title_to': 3.6, 'title_style': 'serif', 'cap_font': 'montserrat', 'cap_back': 'dark',
      'music': None, 'accents': [{'phrase': p, 'text': t} for p, t in CFG['accents']]}
(d / 'montage.json').write_text(json.dumps(m, ensure_ascii=False, indent=1))
(d / 'inserts.plan.json').write_text(json.dumps({'video': f'video:dadaria-reels/{name}', 'made': '2026-11-17', 'version': 'ч1', 'items': items}, ensure_ascii=False, indent=1))
print(name, len(stickers), 'вставок')
