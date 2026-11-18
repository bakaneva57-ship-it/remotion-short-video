"""Реклама Spoteeq: нарезка 5 дублей (паузы вырезаны), плашки с прозрачностью из записей экрана поверх, план текста Ультра -> plan.json."""
import json, re, subprocess, shutil, sys
from pathlib import Path
M = Path(__file__).resolve().parents[2] / 'media/ad-spoteeq'
W = M / 'work'; here = Path(__file__).resolve().parent
ENG = Path(__file__).resolve().parents[4] / 'engine/remotion'
takes = ['1', '2', '3пол', '4', '5']
GAP, PRE, POST = .18, .05, .07
GAPS = [(8.54, .42), (27.46, .42), (55.44, .44), (56.98, .48)]  # (секунда, длина) из voice_gaps; плюс конец ролика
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
# 1б) дорезка пауз на стыках (voice_gaps = 0, правило 14.11): пороги и стыки как в tighten_pauses --joins
PY = str(ENG / '.venv/bin/python'); SEGF = W / 'tight.json'
_d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(W / 'base0.mp4')]))
def voice_gaps(base, lim=.35):  # v7: копия factory.critic.voice_gaps (импорт тянет scipy), паузы меряем как Проверяющий
    import numpy as np
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(base), '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout, dtype=np.int16).astype(np.float32) / 32768
    n = a.size // 320; db = 20 * np.log10(np.sqrt((a[:n * 320].reshape(n, 320) ** 2).mean(axis=1)) + 1e-9)
    loud = db > np.percentile(db, 90) - 21; sp = loud.copy(); i = 0
    while i < n:
        j = i
        while j < n and loud[j] == loud[i]: j += 1
        if loud[i] and j - i < 3: sp[i:j] = False
        i = j
    out, i = [], 0
    while i < n:
        j = i
        while j < n and sp[j] == sp[i]: j += 1
        if not sp[i] and (j - i) * .02 >= lim: out.append((i * .02, (j - i) * .02))
        i = j
    return out
_maps = []
def _mk(seg, st, p):
    def f(t):
        for (a, b), s0 in zip(seg, st):
            if t < a: return s0
            if t <= b: return s0 + t - a
        return p
    return f
for _pass in range(4):   # v7: после резки соседние куски дают новую паузу — режем, пока Проверяющий не увидит 0
    GAPS = voice_gaps(W / 'base0.mp4'); print('gaps', _pass, GAPS)
    if not GAPS: break
    _d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(W / 'base0.mp4')]))
    _c = [(max(0, a + .07), min(_d, a + d - .07)) for a, d in GAPS]
    _seg, _x = [], 0.0
    for a, b in _c: _seg.append([_x, a]); _x = b
    _seg.append([_x, _d]); json.dump(_seg, open(SEGF, 'w'))
    subprocess.run([PY, '-I', str(ENG / 'scripts/tighten_pauses.py'), str(W / 'base0.mp4'), str(W / 'base0t.mp4'), str(SEGF), '--reuse'], check=True)
    _st, _p = [], 0.0
    for a, b in _seg: _st.append(_p); _p += b - a
    _maps.append(_mk(_seg, _st, _p))
    shutil.move(W / 'base0t.mp4', W / 'base0.mp4')
def remap(t):
    for f in _maps: t = f(t)
    return t
for w in words: w['s'], w['e'] = remap(w['s']), remap(w['e'])
print('tight')
# 2) плашки: (файл, начало в записи, длительность, take, слово-якорь)
def at(take, text, nth=0):
    hit = [w for w in words if w['take'] == take and text.lower() in w['text'].lower()]
    return hit[nth]['s']
G, R, S = 'Spoteeq_Edit_Footage_GPT.mov', 'Spoteeq_Edit_Footage_Roblox.mov', 'Spoteeq_Edit_Footage_Spotify.mov'
banners = [(G, 14, 2.4, [w for w in words if 'промокоду' in w['text'].lower()][0]['s'] - .3)]   # v6: только плашка ПРОМОКОД сверху; остальные плашки заменены вставками
banners.sort(key=lambda b: b[3])
for i in range(len(banners) - 1):               # не наезжают друг на друга
    f, ss, d, t = banners[i]; nt = banners[i + 1][3]
    if t + d > nt: banners[i] = (f, ss, max(1.2, nt - t), t)
args = ['ffmpeg', '-v', 'error', '-y', '-i', str(W / 'base0.mp4')]
fc, prev = [], '0:v'
for i, (f, ss, d, t) in enumerate(banners):
    args += ['-ss', str(ss), '-t', f'{d:.2f}', '-i', str(M / f)]
    fc.append(f'[{i+1}:v]scale=560:-1,format=rgba,setpts=PTS-STARTPTS+{t:.3f}/TB[b{i}]')
    fc.append(f'[{prev}][b{i}]overlay=x=260:y=312:enable=\'between(t,{t:.3f},{t+d:.3f})\':eof_action=pass[p{i}]')
    args += ['-i', str(W / 'code.png')]
    fc.append(f"[{len(banners)+1+i}:v]scale=-1:48,format=rgba[c{i}];[p{i}][c{i}]overlay=x=260+165*0.74:y=312+210*0.74:enable='between(t,{t:.3f},{t+d:.3f})'[o{i}]")
    prev = f'o{i}'
subprocess.run([*args, '-filter_complex', ';'.join(fc), '-map', f'[{prev}]', '-map', '0:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-c:a', 'copy', str(W / 'base.mp4')], check=True)
json.dump([dict(f=b[0], ss=b[1], d=b[2], t=round(b[3], 2)) for b in banners], open(here / 'banners.json', 'w'), indent=1)
# 3) план текста
length = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(W / 'base.mp4')]))
phrases, chunk = [], []
for i, w in enumerate(words):
    chunk.append(dict(text=w['text'], to=round(w['e'], 3), **{'from': round(w['s'], 3)}))
    nxt = words[i + 1]['s'] if i + 1 < len(words) else w['e'] + .1
    if len(chunk) >= 4 or len(' '.join(c['text'] for c in chunk) + ' ' + (words[i + 1]['text'] if i + 1 < len(words) else '')) > 22 or re.search(r'[.!?…]$', w['text']) or nxt - w['e'] > .3 or (i + 1 < len(words) and words[i + 1]['take'] != w['take']):
        phrases.append(dict(to=round(min(nxt, chunk[-1]['to'] + .2), 3), words=chunk, **{'from': chunk[0]['from']})); chunk = []
if chunk: phrases.append(dict(to=chunk[-1]['to'], words=chunk, **{'from': chunk[0]['from']}))
for p in phrases: p['to'] = min(p['to'], length)
def A(text, t, d=2.2): return {'from': round(t, 3), 'to': round(t + d, 3), 'text': text}
L='assets/library/'
INS = [dict(**{'from': round(remap(a), 2), 'to': round(remap(b2), 2), 'src': ('etot/ad-spoteeq/logo-' + f[1:] + '.mp4') if f[0] == '@' else L + f}) for a, b2, f in [(2.7, 5.7, '@394'), (10.4, 13.4, 'жизнь-работа-за-ноутом/058-ноут-печатаю-клавиатура.mp4'), (22.4, 25.0, '@239'), (25.6, 28.4, '@391'), (30.9, 33.9, 'экран-монтаж-звук/119-монтажёр-за-пультом.mp4')]]
accents = [A('Нейросети в России', 0, 2.6)]
# остальные акценты убраны: плашки сервисов стоят там же (текст не на тексте)
plan = dict(video='etot/ad-spoteeq/base.mp4', duration=round(length, 3), capMode='ultra', capY=.71, ultraTopSource=.71, smallSize=42, inserts=INS, music=dict(src='assets/music/mixkit-135-mono.mp3', volume=.07), capBack='dark',
            captions=[{'from': p['from'], 'to': p['to'], 'small': '', 'big': ' '.join(x['text'] for x in p['words']), 'key': False} for p in phrases],
            ultra=dict(phrases=phrases, accents=accents, accTop=.63, color='#E8E4AD'))
pub = ENG / 'public/etot/ad-spoteeq'; pub.mkdir(parents=True, exist_ok=True); shutil.copy2(W / 'base.mp4', pub / 'base.mp4')
(here / 'plan.json').write_text(json.dumps(plan, ensure_ascii=False, indent=1))
(here / 'props.json').write_text(json.dumps({'plan': plan}, ensure_ascii=False))
print('ok', round(length, 2), len(phrases))
