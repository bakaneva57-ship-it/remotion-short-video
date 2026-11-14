"""«Монтажная студия» ч4: план ч3 (её «в целом хорошо») + ключевые слова антиквой по всему ролику (её заказ 15.11); без рендера."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'engine'))
from factory.paths import PROJECTS, KNOWLEDGE

video_dir = Path(__file__).resolve().parent
d = PROJECTS / 'dadaria-reels/media/clip-inserts/tf-studio/01'
plan = json.loads((d / 'props.json').read_text())['plan']
# слова в шкале смонтированной основы (plan.words), а не исходника
words = [dict(text=t, startMs=w['from'] * 1000) for w in plan['words'] for t in w['w'].split()]


def norm(s): return re.sub(r'[^\wё-]', '', s.lower())


def locate(phrase):
    wanted = [norm(t) for t in phrase.split()]
    hay = [norm(w['text']) for w in words]
    for i in range(len(hay) - len(wanted) + 1):
        if hay[i:i + len(wanted)] == wanted:
            return words[i]['startMs'] / 1000
    raise SystemExit(f'не нашёл: {phrase}')


# 14–54 с — её экран ноутбука, акцентов там нет (текст на тексте)
picks = [('замотало', 'Замотало монтировать'), ('не так просто', 'Не так просто'), ('три недели', 'Три недели'),
         ('почему ты не читаешь', 'Почему ты не читаешь?'), ('хорошие результаты', 'Хорошие результаты'),
         ('утром', 'Утром — готовые видео'), ('топовый', 'Топовый продукт'), ('хочется сдаться', 'Хочется сдаться'),
         ('дай бог сил', 'Дай Бог сил')]
accents = []
for q, label in picks:
    at = locate(q)
    if accents and at < accents[-1]['to'] + 1:
        continue
    accents.append({'from': round(at, 3), 'to': round(min(at + 2.2, plan['duration']), 3), 'text': label})
# подпись с теми же словами под акцентом молчит (rule:0109, проверено кадром 8 с)
def _dup(c):
    return any(a['from'] - .3 <= c['from'] < a['to'] and set(norm(x) for x in c['big'].split()) <= set(norm(x) for x in a['text'].split())
               for a in accents)
plan['captions'] = [c for c in plan['captions'] if not _dup(c)]
recipe = json.loads((KNOWLEDGE / 'recipes/yudzhisi-ultra.json').read_text())
plan['ultra'] = {'phrases': [], 'accents': accents, 'color': recipe.get('typography', {}).get('accent', {}).get('color', '#E8E4AD')}
(d / 'props-accents-v4.json').write_text(json.dumps({'plan': plan}, ensure_ascii=False, indent=1) + '\n')
print(len(accents), [(a['from'], a['text']) for a in accents])
