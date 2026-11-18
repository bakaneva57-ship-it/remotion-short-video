"""Реклама Spoteeq: нарезка 5 дублей (паузы вырезаны), плашки с прозрачностью из записей экрана поверх, план текста Ультра -> plan.json."""
import json, re, subprocess, shutil, sys
from pathlib import Path
M = Path(__file__).resolve().parents[2] / 'media/ad-spoteeq'
W = M / 'work'; here = Path(__file__).resolve().parent
ENG = Path(__file__).resolve().parents[4] / 'engine/remotion'
takes = ['1', '2', '3пол', '4', '5']
GAP, PRE, POST = .22, .05, .07
fix = {'Clд': 'Claude', 'Clд-код,': 'Code,', 'Relsoв,': 'Reels,', 'SpotyQ.ru,': 'Spoteeq.ru,', 'Джaмиnй,': 'Gemini,', 'жamни': 'Grok',
       'Клота,': 'Claude,', 'жиPT-шка,': 'ChatGPT-шка,', 'SpotiFi.': 'Spotify.', 'SpotiFi,': 'Spotify,', 'нейросеткой': 'нейросетью', 'россии,': 'России,',
       'Playstore,': 'PlayStore,', 'нейросетки,': 'нейросетки,'}
segs, words, tcur = [], [], 0.0
for n in takes:
    ws = json.load(open(W / f'w{n}.json'))
    if n == '2': ws = [w for w in ws if w['startMs'] >= 7600]  # «перепробовала всех блогеров» — не по ТЗ, режем ради лимита 60 с
    cuts, cur = [], None
    for w in ws:
        s, e = w['startMs'] / 1000, w['endMs'] / 1000
        if cur and s - cur[1] <= GAP: cur[1] = e
        else:
            cur = [s, e]; cuts.append(cur)
    cuts = [[max(0, a - PRE), b + POST] for a, b in cuts]
    for i in range(len(cuts) - 1): cuts[i][1] = min(cuts[i][1], cuts[i + 1][0])
    mp = []
    for a, b in cuts:
        segs.append((n, a, b)); mp.append((a, b, tcur)); tcur += b - a
    for w in ws:
        s, e = w['startMs'] / 1000, w['endMs'] / 1000
        for a, b, t0 in mp:
            if a <= s < b:
                t = w['text'].strip()
                words.append(dict(text=fix.get(t, t), s=t0 + s - a, e=t0 + min(e, b) - a, take=n, src=s)); break
print('length', round(tcur, 2))
# 1) база
ins = ''.join(f'-i {W}/c{n}.mp4 ' for n in takes).split()
fc, lab = [], ''
for i, (n, a, b) in enumerate(segs):
    k = takes.index(n)
    fc.append(f'[{k}:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,fps=30[v{i}];[{k}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[a{i}]')
    lab += f'[v{i}][a{i}]'
fc.append(f'{lab}concat=n={len(segs)}:v=1:a=1[v][a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-c:a', 'aac', '-ar', '44100', str(W / 'base0.mp4')], check=True)
# 2) плашки: (файл, начало в записи, длительность, take, слово-якорь)
def at(take, text, nth=0):
    hit = [w for w in words if w['take'] == take and text.lower() in w['text'].lower()]
    return hit[nth]['s']
G, R, S = 'Spoteeq_Edit_Footage_GPT.mov', 'Spoteeq_Edit_Footage_Roblox.mov', 'Spoteeq_Edit_Footage_Spotify.mov'
banners = [
    (G, 4, 2.2, at('1', 'Claude') - .1),        # GPT-6 / нейросети
    (G, 6, 2.2, at('1', 'Opus') + .6),          # Haiku 5.5 / Claude
    (G, 2, 2.4, at('1', 'оплатить') - .3),      # список сервисов: «как оплатить»
    (G, 8, 2.4, at('2', 'Spoteeq') - .1),       # «Подписки на сервисы», Spoteeq
    (G, 2, 2.4, at('2', 'Gemini') - .2),        # список сервисов: Gemini, Claude, ChatGPT
    (S, 4, 2.4, at('3пол', 'Spotify') - .1),    # Spotify Platinum
    (R, 4, 2.2, at('3пол', 'игры') - .5),       # Robux
    (G, 10, 2.2, at('3пол', 'Playstore') + .1 - .6),  # Steam
    (R, 6, 2.4, at('4', 'самым') - .2),         # Подписки на сервисы
    (G, 12, 2.6, at('5', 'промокод') - .1),     # ПРОМОКОД
]
banners.sort(key=lambda b: b[3])
for i in range(len(banners) - 1):               # не наезжают друг на друга
    f, ss, d, t = banners[i]; nt = banners[i + 1][3]
    if t + d > nt: banners[i] = (f, ss, max(1.2, nt - t), t)
args = ['ffmpeg', '-v', 'error', '-y', '-i', str(W / 'base0.mp4')]
fc, prev = [], '0:v'
for i, (f, ss, d, t) in enumerate(banners):
    args += ['-ss', str(ss), '-t', f'{d:.2f}', '-i', str(M / f)]
    fc.append(f'[{i+1}:v]scale=1000:-1,format=rgba,setpts=PTS-STARTPTS+{t:.3f}/TB[b{i}]')
    fc.append(f'[{prev}][b{i}]overlay=x=40:y=1335:enable=\'between(t,{t:.3f},{t+d:.3f})\':eof_action=pass[o{i}]')
    prev = f'o{i}'
subprocess.run([*args, '-filter_complex', ';'.join(fc), '-map', f'[{prev}]', '-map', '0:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-c:a', 'copy', str(W / 'base.mp4')], check=True)
json.dump([dict(f=b[0], ss=b[1], d=b[2], t=round(b[3], 2)) for b in banners], open(here / 'banners.json', 'w'), indent=1)
# 3) план текста
length = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(W / 'base.mp4')]))
phrases, chunk = [], []
for i, w in enumerate(words):
    chunk.append(dict(text=w['text'], to=round(w['e'], 3), **{'from': round(w['s'], 3)}))
    nxt = words[i + 1]['s'] if i + 1 < len(words) else w['e'] + .1
    if len(chunk) >= 4 or re.search(r'[.!?…]$', w['text']) or nxt - w['e'] > .3 or (i + 1 < len(words) and words[i + 1]['take'] != w['take']):
        phrases.append(dict(to=round(min(nxt, chunk[-1]['to'] + .2), 3), words=chunk, **{'from': chunk[0]['from']})); chunk = []
if chunk: phrases.append(dict(to=chunk[-1]['to'], words=chunk, **{'from': chunk[0]['from']}))
for p in phrases: p['to'] = min(p['to'], length)
def A(text, t, d=2.2): return {'from': round(t, 3), 'to': round(t + d, 3), 'text': text}
accents = [A('Нейросети в России', 0, 2.6)]
accents += [A('Spoteeq.ru', at('2', 'Spoteeq') + .1, 2.0), A('Не только нейросети', at('3пол', 'нейросетки') - .4, 1.9),
            A('По самым низким ценам', at('4', 'низким') - .3, 2.0), A('Скидка 15%', at('5', 'пятнадцатипроцентную'), 2.2)]
plan = dict(video='etot/ad-spoteeq/base.mp4', duration=round(length, 3), capMode='ultra', capY=.68, smallSize=42, inserts=[], capBack='dark',
            captions=[{'from': p['from'], 'to': p['to'], 'small': '', 'big': ' '.join(x['text'] for x in p['words']), 'key': False} for p in phrases],
            ultra=dict(phrases=phrases, accents=accents, accTop=.57, color='#E8E4AD'))
pub = ENG / 'public/etot/ad-spoteeq'; pub.mkdir(parents=True, exist_ok=True); shutil.copy2(W / 'base.mp4', pub / 'base.mp4')
(here / 'plan.json').write_text(json.dumps(plan, ensure_ascii=False, indent=1))
(here / 'props.json').write_text(json.dumps({'plan': plan}, ensure_ascii=False))
print('ok', round(length, 2), len(phrases))
