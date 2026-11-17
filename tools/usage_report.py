"""Недельный отчёт: расход Claude по журналам (модели, чаты, агенты, $ по ценам API) + прогресс завода по Базе → knowledge/usage/.

Запуск: python3 tools/usage_report.py [--days 7] [--if-older 7] [--pro-percent 63]
  --if-older N    ничего не делать, если последний отчёт моложе N дней (для начала сессии, как watch_higgsfield)
  --pro-percent   сколько % недельной полосы claude.ai → Settings → Usage показано у пользователя (для калибровки)
Цены API — из knowledge/research/2026-11-07-лимиты-и-сервер.md (обновлять при смене цен). Подписка денег не берёт;
доллары нужны, чтобы сравнивать недели и модели, и чтобы понять, сколько работы помещается в тариф.
"""
import argparse, collections, datetime as dt, glob, json, os, sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.expanduser('~/.claude/projects')
OUT = os.path.join(HOME, 'knowledge', 'usage')
TZ = dt.timezone(dt.timedelta(hours=7))  # Дананг
# $ за 1 млн токенов: вход, кеш 5 мин, кеш 1 ч, чтение кеша, выход (7.11.2026)
PRICE = {
    'opus': (4, 5, 8, 0.20, 20),
    'sonnet': (2, 2.5, 4, 0.10, 10),
    'haiku': (0.10, 0.125, 0.20, 0.01, 0.50),
    'fable': (10, 12.5, 20, 0.25, 50),
}


def family(model):
    return next((f for f in PRICE if f in (model or '')), None)


def cost(u, fam):
    pi, p5, p1, pr, po = PRICE[fam]
    cc = u.get('cache_creation') or {}
    w5, w1 = cc.get('ephemeral_5m_input_tokens', 0), cc.get('ephemeral_1h_input_tokens', 0)
    if not cc:
        w1 = u.get('cache_creation_input_tokens', 0)
    return (u.get('input_tokens', 0) * pi + w5 * p5 + w1 * p1
            + u.get('cache_read_input_tokens', 0) * pr + u.get('output_tokens', 0) * po) / 1e6


def read_usage(since):
    seen, rows = set(), []
    for f in glob.glob(LOGS + '/**/*.jsonl', recursive=True):
        if '/memory/' in f or os.path.getmtime(f) < since.timestamp():
            continue
        agent = '/subagents/' in f
        meta = {}
        if agent and os.path.exists(f[:-6] + '.meta.json'):
            try:
                meta = json.load(open(f[:-6] + '.meta.json'))
            except ValueError:
                pass
        chat = (f.split('/')[-3] if agent else os.path.basename(f)[:-6])[:8]
        with open(f, errors='ignore') as fh:
            for line in fh:
                if '"assistant"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                m = d.get('message') or {}
                u, fam = m.get('usage'), family(m.get('model'))
                if not u or not fam or m.get('id') in seen:
                    continue
                seen.add(m.get('id'))
                t = dt.datetime.fromisoformat(d['timestamp'].replace('Z', '+00:00'))
                if t < since:
                    continue
                ctx = u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0) + u.get('cache_read_input_tokens', 0)
                rows.append({'day': t.astimezone(TZ).strftime('%d.%m'), 'fam': fam, 'agent': agent, 'chat': chat,
                             'run': os.path.basename(f) if agent else None, 'what': meta.get('description', ''),
                             'type': meta.get('agentType', ''), 'usd': cost(u, fam), 'ctx': ctx})
    return rows


def read_progress(since):
    c = collections.Counter()
    for f in glob.glob(os.path.join(HOME, 'base', 'events', '*.jsonl')):
        for line in open(f, errors='ignore'):
            try:
                e = json.loads(line)
                if dt.datetime.fromisoformat(e['time']) >= since:
                    c[e['type']] += 1
                    # ролики и версии — только сделанные заводом (не перенос старых в Базу 3–4.11)
                    if e['type'] in ('video.created', 'video.version_rendered') and str(e.get('source', '')).startswith('tools/factory'):
                        c[e['type'] + '/factory'] += 1
            except (ValueError, KeyError):
                continue
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=7)
    ap.add_argument('--if-older', type=float)
    ap.add_argument('--pro-percent', type=float, help='%% недельной полосы в claude.ai у пользователя')
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    state_path = os.path.join(OUT, 'last.json')
    now = dt.datetime.now(TZ)
    if a.if_older and os.path.exists(state_path):
        last = dt.datetime.fromisoformat(json.load(open(state_path))['time'])
        if (now - last).days < a.if_older:
            print(f'Отчёт расхода: был {last:%d.%m}, рано')
            return
    since = now - dt.timedelta(days=a.days)
    rows, prog = read_usage(since), read_progress(since)
    total = sum(r['usd'] for r in rows)
    by = lambda key: sorted(((k, sum(r['usd'] for r in g)) for k, g in _group(rows, key).items()), key=lambda x: -x[1])
    main_usd = sum(r['usd'] for r in rows if not r['agent'])
    L = [f'# Расход и прогресс за {a.days} дней: {since:%d.%m} – {now:%d.%m.%Y}', '',
         f'Сделано `tools/usage_report.py`. Доллары — по ценам API (подписка их не списывает), чтобы сравнивать недели.', '',
         '## Расход', '',
         f'- **Всего ≈ ${total:.0f}** · главные чаты ${main_usd:.0f} ({main_usd / max(total, 1e-9):.0%}) · агенты ${total - main_usd:.0f}',
         '- По моделям: ' + ', '.join(f'{k} ${v:.0f}' for k, v in by('fam')),
         '- По дням: ' + ', '.join(f'{k} ${v:.0f}' for k, v in sorted(by('day'), key=lambda x: x[0][3:] + x[0][:2])),
         f'- Ответов Claude: {len(rows)}; контекст на ответ (медиана): '
         f'{sorted(r["ctx"] for r in rows)[len(rows) // 2] // 1000 if rows else 0} тыс. токенов', '']
    if a.pro_percent:
        L += [f'- **Калибровка:** у неё {a.pro_percent:.0f} % недельной полосы ⇒ 1 % ≈ ${total / a.pro_percent:.1f}, '
              f'вся неделя тарифа ≈ ${total / a.pro_percent * 100:.0f} по ценам API', '']
    L += ['### Чаты', '', '| Чат | Модели | $ |', '|---|---|---|']
    for chat, usd in by('chat')[:8]:
        fams = sorted({r['fam'] for r in rows if r['chat'] == chat})
        L.append(f'| `{chat}` | {", ".join(fams)} | {usd:.0f} |')
    runs = _group([r for r in rows if r['agent']], 'run')
    if runs:
        L += ['', '### Агенты (проверка: механика не должна идти на Opus)', '', '| Агент | Тип | Модель | $ |', '|---|---|---|---|']
        for run, g in sorted(runs.items(), key=lambda x: -sum(r['usd'] for r in x[1]))[:15]:
            fams = ', '.join(sorted({r['fam'] for r in g}))
            flag = ' ⚠️' if 'opus' in fams else ''
            L.append(f'| {g[0]["what"][:40]} | {g[0]["type"]} | {fams}{flag} | {sum(r["usd"] for r in g):.2f} |')
    made, versions = prog['video.created/factory'], prog['video.version_rendered/factory']
    L += ['', '## Прогресс (по Базе)', '',
          f'- Новых роликов через Студию: **{made}** · черновиков (версий): **{versions}** · правок от неё: {prog["feedback.said"]} · '
          f'утверждённых правил: {prog["rule.approved"]} · найденных ошибок: {prog["error.found"]} · исследований: {prog["research.recorded"]}',
          f'- ≈ ${total / versions:.1f} на черновик (вместе со стройкой завода)' if versions else '- Черновиков не было', '']
    path = os.path.join(OUT, f'{now:%Y-%m-%d}.md')
    open(path, 'w').write('\n'.join(L) + '\n')
    json.dump({'time': now.isoformat(), 'report': os.path.relpath(path, HOME), 'usd': round(total, 1)},
              open(state_path, 'w'), ensure_ascii=False)
    print('\n'.join(L))
    print(f'\n→ {os.path.relpath(path, HOME)}', file=sys.stderr)


def _group(rows, key):
    g = collections.defaultdict(list)
    for r in rows:
        g[r[key]].append(r)
    return g


if __name__ == '__main__':
    main()
