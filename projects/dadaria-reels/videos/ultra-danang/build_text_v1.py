"""«Дананг vs Бали» ч6: Ультра как «Лента» — фразы по словам, акценты антиквой + её одобренные вставки на весь кадр; без рендера."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'engine'))
from factory.paths import ENGINE, PROJECTS, KNOWLEDGE

video_dir = Path(__file__).resolve().parent
d = PROJECTS / 'dadaria-reels/media/clip-inserts/ultra-danang/01'
pub = ENGINE / 'public/etot/ultra-danang-02'
pub.mkdir(parents=True, exist_ok=True)
for name in ['plan.json', 'montage.json']:
    backup = d / name.replace('.json', '.before-text-v1.json')
    if not backup.exists():
        shutil.copy2(d / name, backup)

words = json.loads((d / 'words.json').read_text())
fix = {'Донанг': 'Дананг', 'донанк,': 'Дананг,', 'денанге,': 'Дананге,', 'балей': 'Бали', 'бали,': 'Бали,', 'бали': 'Бали',
       'бале.': 'Бали.', 'бале': 'Бали', 'бале,': 'Бали,', 'бали.': 'Бали.', 'Бали': 'Бали', 'ррядомй': 'рядом', 'смотрю,ч': 'смотрю, что',
       'ходят,ни': 'ходят,', 'спортики,': 'спортики,', 'лайфtyle,': 'лайфстайл,', 'россии': 'России', 'россии,': 'России,',
       'японии,': 'Японии,', 'китае,': 'Китае,', 'ДУ': 'У', 'нахавалась': 'наелась', 'и--и': 'и', 'продукты,—': 'продукты —',
       'хуйнеёй': 'х*йнёй', 'ту': 'тут', 'горница,': 'Горница,'}
for w in words:
    t = w['text'].strip()
    w['text'] = fix.get(t, t)


def censor(text):
    for pattern, sub in [('блядь', 'бл*дь'), ('хуйн', 'х*йн'), ('нихуя', 'ни*уя'), ('ебал', 'еб*л'), ('сосёт', 'сосёт')]:
        text = re.sub(pattern, sub, text, flags=re.I)
    return text


phrases, chunk = [], []
for i, w in enumerate(words):
    if not w['text']:
        continue
    chunk.append(dict(text=censor(w['text']), frm=round(w['startMs'] / 1000, 3), to=round(w['endMs'] / 1000, 3)))
    nxt = words[i + 1]['startMs'] / 1000 if i + 1 < len(words) else w['endMs'] / 1000 + .12
    end = bool(re.search(r'[.!?…]$', w['text']))
    if len(chunk) >= 4 or end or nxt - w['endMs'] / 1000 > .35:
        phrases.append(dict(frm=chunk[0]['frm'], to=round(min(nxt, chunk[-1]['to'] + .2), 3), words=chunk))
        chunk = []
if chunk:
    phrases.append(dict(frm=chunk[0]['frm'], to=chunk[-1]['to'], words=chunk))
for ph in phrases:
    ph['from'] = ph.pop('frm')
    for x in ph['words']:
        x['from'] = x.pop('frm')


def norm(s): return re.sub(r'[^\wё-]', '', s.lower())


def locate(phrase, default):
    wanted = [norm(t) for t in phrase.split()]
    hay = [norm(w['text']) for w in words]
    for i in range(len(hay) - len(wanted) + 1):
        if hay[i:i + len(wanted)] == wanted:
            return words[i]['startMs'] / 1000
    return default


# Ключевые слова — шрифтом заголовка, по всему ролику (её заказ 15.11), не на её вставках.
accents = [dict(frm=0, to=3.15, text='Дананг vs Бали', top=.16)]
# фразы выбраны в промежутках между её вставками (вставка = картинка, слово поверх неё не ставим)
for query, label, default in [('странная обстановка', 'Странная обстановка', 9), ('мне становится противно', 'Противно', 30),
                              ('странным прошлым', 'Странное прошлое', 43), ('первый опыт эмиграции', 'Первый опыт эмиграции', 52.6),
                              ('абсолютно разные мозги', 'Абсолютно разные мозги', 70), ('в четвёртый раз я их нашла', 'В четвёртый раз', 98),
                              ('всё остальное', 'Всё остальное не дешевле', 128.4),
                              ('только из-за людей', 'Только из-за людей', 144), ('всё в описании', 'Всё в описании', 149)]:
    at = locate(query, default)
    # top .44: выше строки субтитров (0,68), иначе Проверяющий видит текст на тексте (rule:0109, ч6 71,5 с)
    accents.append(dict(frm=round(at, 3), to=round(at + 2.2, 3), text=label, top=.44))
for a in accents:
    a['from'] = a.pop('frm')

# после дорезки пауз (15.11): вставки и слова в новой шкале — montage.json/words.json от tools/retime.py
montage = json.loads((d / 'montage.json').read_text())
stickers = []
for s in montage['stickers']:
    shutil.copy2(d / s['file'], pub / s['file'])
    stickers.append(dict(src=f"etot/ultra-danang-02/{s['file']}", **{'from': s['from']}, to=round(s['from'] + s['len'], 3), x=0, y=0, w=1, full=True))


def on_insert(t0, t1): return any(s['from'] < t1 and t0 < s['to'] for s in stickers)


# акцент на вставке убираем: сдвиг уводит слово от речи (проверено кадром 6,7 с)
accents = accents[:1] + [a for a in accents[1:] if not any(s['from'] < a['to'] and a['from'] < s['to'] for s in stickers)]
# заголовок уходит до первой вставки
accents[0]['to'] = min(accents[0]['to'], stickers[0]['from'])

def _anorm(s): return re.sub(r'[^\wё]', '', s.lower())
phrases = [p for p in phrases if not any(_anorm(' '.join(w['text'] for w in p['words'])) == _anorm(a['text'])
                                         and a['from'] <= p['from'] < a['from'] + 1.5 for a in accents)]
# подпись не пересекает стык вставки (rule:0109) и не пропадает (rule:0161): фраза делится на границе вставки
bounds = sorted({st['from'] for st in stickers} | {st['to'] for st in stickers})
for bnd in bounds:
    out = []
    for ph in phrases:
        if ph['from'] < bnd < ph['to'] - .05:
            A = [w for w in ph['words'] if w['from'] < bnd]
            B = [w for w in ph['words'] if w['from'] >= bnd] or [dict(A[-1])]
            out.append(dict(ph, to=bnd, words=A))
            out.append(dict(ph, **{'from': bnd}, words=B))
        else:
            out.append(ph)
    phrases = out
length = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(d / 'source-tight2.mp4')]))
for ph in phrases:
    ph['to'] = min(length, ph['to'])
for a in accents:
    a['to'] = min(length, a['to'])
recipe = json.loads((KNOWLEDGE / 'recipes/yudzhisi-ultra.json').read_text())
plan = dict(video='etot/ultra-danang-02/base.mp4', duration=round(length, 3), capMode='ultra', capY=.68, smallSize=42, inserts=[],
            stickers=stickers,
            captions=[{'from': p['from'], 'to': p['to'], 'small': '', 'big': ' '.join(w['text'] for w in p['words']), 'key': False} for p in phrases],
            ultra=dict(phrases=phrases, accents=accents, color=recipe.get('typography', {}).get('accent', {}).get('color', '#E8E4AD')))
shutil.copy2(d / 'source-tight2.mp4', pub / 'base.mp4')
for target, data in [(d / 'plan.json', plan), (video_dir / 'TEXT-PLAN-V1.json', plan), (d / 'props-text-v1.json', {'plan': plan})]:
    target.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
print(f'{length:.2f} s; {len(phrases)} phrases; {len(accents)} accents; {len(stickers)} inserts')
