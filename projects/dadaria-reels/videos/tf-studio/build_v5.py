"""«Монтажная студия» ч5: план ч4 на основе без пауз (tighten_pauses --words --joins) + «по своей»; без рендера."""
import bisect
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'engine'))
from factory.paths import ENGINE, PROJECTS

video_dir = Path(__file__).resolve().parent
pub = ENGINE / 'public/etot/tf-studio-01'
chunks = json.loads((pub / 'tight.json').read_text())  # [[начало, конец], ...] в старой шкале
starts = [a for a, _ in chunks]
offs, acc = [], 0.0
for a, b in chunks:
    offs.append(acc)
    acc += b - a


def m(t):
    """старое время → новое; время в вырезанной паузе прижимается к началу следующего куска"""
    i = bisect.bisect_right(starts, t) - 1
    if i < 0:
        return 0.0
    a, b = chunks[i]
    return round(offs[i] + min(t, b) - a, 3)


plan = json.loads((video_dir / 'PLAN-V4.json').read_text())
plan['video'] = 'etot/tf-studio-01/base-tight.mp4'
plan['duration'] = round(acc, 3)
for key in ['captions', 'words', 'stickers', 'inserts', 'lists', 'nums', 'zooms']:
    for x in plan.get(key) or []:
        x['from'], x['to'] = m(x['from']), m(x['to'])
for a in plan['ultra']['accents']:
    a['from'], a['to'] = m(a['from']), m(a['to'])
for k in ['title']:
    if plan.get(k):
        plan[k]['to'] = m(plan[k]['to'])
if plan.get('outro'):
    plan['outro']['from'] = m(plan['outro']['from'])
for x in plan['captions'] + plan['words']:
    for f in ('big', 'small', 'w'):
        if isinstance(x.get(f), str):
            x[f] = x[f].replace('посвоей', 'по своей')
plan['captions'] = [c for c in plan['captions'] if c['to'] > c['from']]
plan['stickers'] = [s for s in plan['stickers'] if s['to'] - s['from'] >= 1]
(video_dir / 'PLAN-V5.json').write_text(json.dumps(plan, ensure_ascii=False, indent=1) + '\n')
(PROJECTS / 'dadaria-reels/media/clip-inserts/tf-studio/01/props-v5.json').write_text(json.dumps({'plan': plan}, ensure_ascii=False) + '\n')
print(plan['duration'], len(plan['captions']), len(plan['stickers']), [(a['from'], a['text']) for a in plan['ultra']['accents']][:3])
