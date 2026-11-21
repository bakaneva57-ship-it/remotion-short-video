"""Два этапа допуска карусели: объективный DOM/PNG и независимая рецензия, связанные с SHA256 версии."""
from __future__ import annotations
import hashlib
import json
import re
import html as html_lib
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

def _read_object(file: Path) -> dict[str, Any]:
    try:
        value = json.loads(file.read_text())
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}

CRITERIA = ('clarity', 'story', 'interest', 'voice', 'facts', 'visual', 'cta')

ROOT = Path(__file__).resolve().parents[2]
TELEGRAM = ROOT / 'knowledge/cd/tg-channel-2026.jsonl'
VOICE_GUIDE = ROOT / 'knowledge/cd/her-voice.md'
STRUCTURE_RULES = ROOT / 'projects/dadaria-reels/carousels/RULES.md'
STRUCTURES = ('story', 'mistake', 'myth')


def _phrase(text: Any) -> str:
    return ' '.join(text.casefold().split()) if isinstance(text, str) else ''


@lru_cache(maxsize=2)
def _telegram_posts(mtime_ns: int, size: int) -> tuple[str, ...]:
    with TELEGRAM.open() as source:
        return tuple(_phrase(json.loads(line).get('text')) for line in source if line.strip())


def telegram_voice_matches(taste: dict[str, Any], slides: dict[int, str]) -> bool:
    review = taste.get('telegram_voice')
    if not isinstance(review, dict) or review.get('matches') is not True:
        return False
    if sorted(slides) != review.get('reviewed_slides') or not slides:
        return False
    comparisons = review.get('comparisons')
    if not isinstance(comparisons, list) or not comparisons:
        return False
    try:
        guide = _phrase(VOICE_GUIDE.read_text())
        stat = TELEGRAM.stat()
        posts = _telegram_posts(stat.st_mtime_ns, stat.st_size)
    except (OSError, ValueError, AttributeError):
        return False
    for item in comparisons:
        if not isinstance(item, dict) or type(item.get('slide')) is not int:
            return False
        slide = _phrase(slides.get(item['slide']))
        slide_quote = _phrase(item.get('slide_quote'))
        telegram_quote = _phrase(item.get('telegram_quote'))
        guide_quote = _phrase(item.get('guide_quote'))
        if not (slide_quote and slide_quote in slide and telegram_quote
                and any(telegram_quote in post for post in posts)
                and guide_quote and guide_quote in guide and _phrase(item.get('reason'))):
            return False
    return True


def structure_matches(structure: Any, taste: dict[str, Any], slide_numbers: list[int]) -> bool:
    if structure not in STRUCTURES or slide_numbers != list(range(1, 11)):
        return False
    review = taste.get('structure_review')
    if not isinstance(review, dict) or review.get('structure') != structure:
        return False
    rows = review.get('slides')
    return isinstance(rows, list) and len(rows) == len(slide_numbers) and all(
        isinstance(row, dict) and type(row.get('slide')) is int and row['slide'] == number
        and row.get('matches') is True and _phrase(row.get('reason'))
        for number, row in zip(slide_numbers, rows)
    )


def revision(folder: Path) -> str:
    digest = hashlib.sha256()
    for sub, ext in [('html', '*.html'), ('png', '*.png')]:
        for file in sorted((folder / sub).glob(ext)):
            digest.update(f'{sub}/{file.name}\0'.encode())
            digest.update(file.read_bytes())
    return digest.hexdigest()

def check(folder: Path) -> dict[str, Any]:
    version = revision(folder)
    files = sorted((folder / 'png').glob('*.png'))
    checks: list[dict[str, Any]] = []
    def add(id: str, ok: bool, detail: str) -> None:
        checks.append(dict(id=id, ok=ok, detail=detail))
    add('slides', bool(files), f'{len(files)} слайдов')
    expected = [f'{i:02}' for i in range(1, len(files) + 1)]
    add('sequence', [p.stem for p in files] == expected, 'Полный последовательный набор')
    for f in files:
        try:
            from PIL import Image
            with Image.open(f) as image:
                ok = image.format == 'PNG' and image.size == (1080, 1350)
                image.verify()
            with Image.open(f) as image:
                image.load()
        except (OSError, ValueError, ImportError, SyntaxError):
            ok = False
        add(f'png-{f.stem}', ok, f'{f.name}: 1080×1350')
    add('html', sorted(p.stem for p in (folder / 'html').glob('*.html')) == expected, 'HTML соответствует всем PNG')
    # 19.11 t-photo-checks-code: повтор кадра (тут и в других каруселях), тёмное, мелкое, отклонённое — кодом, до Критика.
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location('photo_check', Path(__file__).resolve().parents[2] / 'tools/photo_check.py')
        pc = importlib.util.module_from_spec(spec); spec.loader.exec_module(pc)  # type: ignore[union-attr]
        res = pc.check(folder)
        add('photos', not res['blockers'], '; '.join(res['blockers'])[:400] or f"фото: {res['photos']}, без повторов/тёмных/мелких")
    except ImportError:
        pass
    catalog = {}
    pool = folder.parents[1] / 'media/photo-pool/pool.json'
    if pool.is_file():
        try:
            catalog = {x['file']: x for x in json.loads(pool.read_text()) if isinstance(x, dict) and 'file' in x}
        except (ValueError, TypeError):
            pass
    rejected_file = Path(__file__).resolve().parents[2] / 'knowledge/formats/carousels/rejected-photos.json'
    rejected = _read_object(rejected_file)
    used = set()
    prose = []
    slide_texts = {}
    for html in (folder / 'html').glob('*.html'):
        markup = html.read_text()
        from urllib.parse import unquote
        used.update(unquote(m) for m in re.findall(r'photo-pool/([^"<>]+\.(?:jpg|png|jpeg))', markup))
        visible = re.sub(r'<(style|script)\b[^>]*>.*?</\1>', '', markup, flags=re.S | re.I)
        prose.append(html_lib.unescape(re.sub(r'<[^>]+>', '', visible)))
        if html.stem in expected:
            slide_texts[int(html.stem)] = html_lib.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<head\b[^>]*>.*?</head>', '', visible, flags=re.S | re.I)))
    if (folder / 'caption.txt').is_file():
        prose.append((folder / 'caption.txt').read_text())
    add('no-long-dashes', all('—' not in text for text in prose), 'Запрет длинных тире в видимом тексте и подписи')
    for name in sorted(used):
        add('photo-not-rejected-' + name, name not in rejected, f'{name}: не отвергнуто пользователем')
        info = catalog.get(name, {})
        add('photo-source-' + name, bool(info), f'{name}: есть первичный каталог')
        try:
            from PIL import Image
            with Image.open(pool.parent / name) as image:
                spread = max(hi - lo for lo, hi in image.convert('RGB').getextrema())
            photo_ok = spread > 3
        except (OSError, ValueError, ImportError):
            photo_ok = False
        add('photo-visible-' + name, photo_ok, f'{name}: фото декодируется и не является пустым/чёрным экспортом')

        # 19.11 её решение: «можешь использовать все мои любые фотографии… даже в этом образе, не в этом образе» — проверка «портрет не старше двух лет» снята.

    layout = _read_object(folder / 'qa/layout.json')
    add('layout-version', layout.get('revision') == version, 'DOM проверен для текущей версии')
    raw_slides = layout.get('slides', [])
    slides = raw_slides if isinstance(raw_slides, list) and all(isinstance(s, dict) for s in raw_slides) else []
    add('layout-slides', [s.get('slide') for s in slides] == list(range(1, len(files) + 1)), 'Проверены все слайды')
    for s in slides:
        errors = s.get('errors', ['Нет результата DOM'])
        valid = isinstance(errors, list) and all(isinstance(e, str) for e in errors)
        add(f'layout-{s.get("slide")}', valid and not errors, '; '.join(errors) if valid and errors else 'Поля, изображения, текст и пересечения в норме' if valid else 'Повреждён DOM отчёт')
    if _read_object(folder / 'review-policy.json').get('contrast_required'):
        add('contrast', bool(slides) and all(isinstance(s.get('contrast'), dict) and s['contrast'].get('passed') is True and bool(s['contrast'].get('lines')) for s in slides), 'Измерен контраст букв на реальном фоне всех слайдов')
    # 20.11 её слова: «минимум 10 слайдов… ты снова это забыла» (правило 18.11; 13 прошла с 6 слайдами) — кодом, не памятью.
    if not _read_object(folder / 'review-policy.json').get('short_ok'):
        add('min-slides', len(files) >= 10, f'{len(files)} слайдов, нужно ≥ 10 (её правило 18.11)')
    # 20.11 исследование «как делают другие»: хук ≤ 12 слов (заголовок 1-го слайда)
    try:
        import re as _re
        first = (folder / 'html/01.html').read_text(errors='ignore') if (folder / 'html/01.html').is_file() else ''
        m = _re.search(r'<h[12][^>]*>(.*?)</h[12]>', first, _re.S) or _re.search(r'class="[^"]*\btitle\b[^"]*"[^>]*>(.*?)</', first, _re.S)
        if m:
            words = len(_re.sub(r'<[^>]+>', ' ', m.group(1)).split())
            add('hook-length', words <= 12, f'хук: {words} слов (≤ 12)')
    except OSError:
        pass
    # 20.11 её слова: «мы почему-то не читаем мои правки»: каждая её правка к карусели должна быть внесена в review-brief.json
    # (source_event, sources[] или items[].source) — иначе допуска нет, сколько бы ни дал Критик.
    try:
        from . import events as _E
        num = folder.name.split('-')[0]
        brief_raw = (folder / 'review-brief.json').read_text() if (folder / 'review-brief.json').is_file() else ''
        mine = [e for e in _E.find('feedback.said', f'video:{folder.parent.parent.name}/carousel-{num}') if e.get('actor') == 'user'
                and len((e.get('data') or {}).get('quote', '')) > 25]
        missed = [e for e in mine if e['id'] not in brief_raw]
        add('her-edits', not missed, ('неучтённые её правки: ' + '; '.join(f"{e['time'][:16]} «{e['data']['quote'][:70]}…» ({e['id']})" for e in missed))[:600]
            if missed else f'все её правки ({len(mine)}) внесены в review-brief.json')
    except Exception as exc:  # noqa: BLE001 — проверка не должна ронять Студию
        add('her-edits', False, f'не удалось прочитать её правки: {exc}')
    technical = bool(checks) and all(c['ok'] for c in checks)
    taste = _read_object(folder / 'critic/taste.json')
    raw_criteria = taste.get('criteria', {})
    criteria = raw_criteria if isinstance(raw_criteria, dict) else {}
    complete = all(isinstance(criteria.get(k), dict) and isinstance(criteria[k].get('score'), (int, float))
                   and 0 <= criteria[k]['score'] <= 100 and bool(criteria[k].get('reason')) for k in CRITERIA)
    taste_ok = (taste.get('revision') == version and complete and bool(taste.get('reviewer'))
                and taste.get('viewed_slides') == list(range(1, len(files) + 1)) and bool(taste.get('sources'))
                and taste.get('blockers') == [] and all(criteria[k]['score'] >= 80 for k in CRITERIA))
    score = round(sum(criteria[k]['score'] for k in CRITERIA) / len(CRITERIA), 1) if complete else None
    brief = _read_object(folder / 'review-brief.json')
    editorial_blockers = []
    # 21.11 её слова к 21/22: «у нас должен быть ответ перед каждой каруселью: какая её цель? Кого она приведёт и какое целевое действие?»
    # — без purpose.json {goal, audience, action} карусель не одобряется.
    purpose = _read_object(folder / 'purpose.json')
    missing_purpose = [k for k in ('goal', 'audience', 'action') if not isinstance(purpose.get(k), str) or not purpose[k].strip()]
    if missing_purpose:
        editorial_blockers.append(f'Цель: нет purpose.json с {", ".join(missing_purpose)}')
    if not telegram_voice_matches(taste, slide_texts):
        editorial_blockers.append('Голос: нужна подтверждённая сверка с Telegram Даши и паспортом её речи')
    structure = brief.get('structure')
    if structure is not None and not structure_matches(structure, taste, list(range(1, len(files) + 1))):
        editorial_blockers.append('Структура: нет подтверждения всех 10 шагов выбранной структуры')
    requirements = brief.get('items', [])
    if requirements or structure is not None:
        brief_hash = hashlib.sha256((folder / 'review-brief.json').read_bytes()).hexdigest()
        feedback = taste.get('feedback', {})
        covered = isinstance(requirements, list) and isinstance(feedback, dict) and all(
            isinstance(item, dict) and isinstance(item.get('id'), str)
            and isinstance(feedback.get(item['id']), dict)
            and feedback[item['id']].get('addressed') is True and bool(feedback[item['id']].get('evidence'))
            for item in requirements
        )
        current = taste.get('brief_revision') == brief_hash
        taste_ok = taste_ok and covered and current
        if structure is not None and not current:
            editorial_blockers.append('Структура: рецензия должна ссылаться на текущий review-brief.json')
    allowed = technical and taste_ok and not editorial_blockers and score is not None and score >= 85
    return dict(revision=version, technical={'passed': technical, 'checks': checks}, taste=taste,
                taste_score=score, editorial_blockers=editorial_blockers, allowed=allowed, verdict='Можно смотреть' if allowed else 'На доработке')

def save(folder: Path) -> dict[str, Any]:
    result = check(folder)
    (folder / 'critic').mkdir(exist_ok=True)
    (folder / 'critic/report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return result

def editorial_decision(folder: Path, version: str) -> str | None:
    acceptance = _read_object(folder / 'critic/acceptance.json')
    if acceptance.get('accepted_by') != 'user' or not acceptance.get('source'):
        return None
    if acceptance.get('decision') == 'taken_in_work':
        return 'taken_in_work'
    if acceptance.get('revision') == version:
        return 'preview' if acceptance.get('decision') == 'preview' else 'accepted'
    return None


def _status(folder: Path) -> dict[str, Any]:
    # Исключение только для конкретной версии, прямо принятой пользователем.
    acceptance = _read_object(folder / 'critic/acceptance.json')
    version = revision(folder)
    if acceptance.get('revision') == version and acceptance.get('accepted_by') == 'user' and acceptance.get('source'):
        verdict = 'Показ по твоей просьбе' if acceptance.get('decision') == 'preview' else 'Принята тобой'
        return {'required': False, 'revision': version, 'allowed': True, 'verdict': verdict}
    result = check(folder)
    taste_blockers = result['taste'].get('blockers')
    if not isinstance(taste_blockers, list):
        taste_blockers = []
    return {'required': True, 'revision': result['revision'], 'allowed': result['allowed'],
            'verdict': result['verdict'], 'technical_passed': result['technical']['passed'],
            'taste_score': result['taste_score'], 'criteria': result['taste'].get('criteria', {}),
            'blockers': [*result['editorial_blockers'], *taste_blockers], 'reviewer': result['taste'].get('reviewer', '')}


@lru_cache(maxsize=128)
def _cached_status(folder: str, signature: tuple, today: str) -> dict[str, Any]:
    return _status(Path(folder))

def status(folder: Path) -> dict[str, Any]:
    # Декодируем версию один раз, не все слайды заново при каждом запросе картинки.
    # Любое изменение файлов/отзывов/каталога инвалидирует кэш до выдачи.
    files = sorted((folder / 'html').glob('*.html')) + sorted((folder / 'png').glob('*.png'))
    files += [Path(__file__).resolve().parents[2] / 'knowledge/formats/carousels/rejected-photos.json', folder / 'caption.txt', folder / 'qa/layout.json', folder / 'critic/taste.json', folder / 'critic/acceptance.json',
              folder / 'review-policy.json', folder / 'review-brief.json', folder / 'purpose.json', folder.parents[1] / 'media/photo-pool/pool.json']
    files += [TELEGRAM, VOICE_GUIDE, STRUCTURE_RULES]
    signature = []
    try:
        for file in files:
            st = file.stat() if file.exists() else None
            signature.append((str(file), st.st_mtime_ns if st else None, st.st_size if st else None))
    except OSError:
        return {'required': True, 'allowed': False, 'revision': '', 'verdict': 'Слайды обновляются'}
    # 20.11 баг: после смены правил проверки (≥10 слайдов, её правки) Студия показывала старое «Можно смотреть» у 04/09/10.
    # В отпечаток — код проверки, photo_check и id её правок к этой карусели (новая правка сразу снимает допуск).
    for code in (Path(__file__).resolve(), Path(__file__).resolve().parents[2] / 'tools/photo_check.py'):
        signature.append((str(code), code.stat().st_mtime_ns if code.exists() else None, None))
    try:
        from . import events as _E
        num = folder.name.split('-')[0]
        signature.append(('her-edits', tuple(e['id'] for e in _E.find('feedback.said', f'video:{folder.parent.parent.name}/carousel-{num}')), None))
    except Exception:  # noqa: BLE001
        pass
    # Кэш на диске (её жалоба 20.11 «очень медленно грузится студия»): проверка ~3 с на карусель, раньше пересчитывалась
    # для всех 13 после любого рестарта/смены дня. Ключ — те же отпечатки файлов; пересчёт только у изменившейся карусели.
    key = hashlib.sha256(repr((signature, date.today().isoformat())).encode()).hexdigest()
    disk = folder / 'critic' / 'status-cache.json'
    cached = _read_object(disk)
    if cached.get('key') == key and isinstance(cached.get('status'), dict):
        return cached['status']
    result = _cached_status(str(folder.resolve()), tuple(signature), date.today().isoformat())
    try:
        disk.parent.mkdir(exist_ok=True)
        disk.write_text(json.dumps({'key': key, 'status': result}, ensure_ascii=False))
    except OSError:
        pass
    return result
