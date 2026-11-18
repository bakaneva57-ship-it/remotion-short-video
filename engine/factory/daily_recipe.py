"""Пять рефов дня с адаптациями: стабильная подборка, выбор темы и контекст для загрузки исходников."""
from __future__ import annotations

import fcntl
import hashlib
import json
import re
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

from .paths import KNOWLEDGE

ROOT = KNOWLEDGE / 'cd'


def today() -> str:
    return datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).date().isoformat()


def _day(value: str) -> str:
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('неверная дата подборки')
    return date.fromisoformat(value).isoformat()


@contextmanager
def _locked(root: Path):
    folder = root / 'daily'
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / '.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield folder


def _save(path: Path, value: dict) -> None:
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    tmp.replace(path)


def get(day: str | None = None, *, root: Path = ROOT) -> dict:
    day = _day(day or today())
    with _locked(root) as folder:
        path = folder / f'{day}.json'
        if path.exists():
            return json.loads(path.read_text())
        library = json.loads((root / 'library.json').read_text())
        angles = json.loads((root / 'recipe-angles.json').read_text())['authors']
        candidates = [v for v in library['videos'] if v['author'] in angles
                      and v.get('kind') == 'top' and v.get('ratio_to_author_median', 0) >= 3
                      and v.get('views', 0) > 0]
        # Дата меняет порядок; один автор на день. Сохранённый день уже не пересчитываем.
        candidates.sort(key=lambda v: hashlib.sha256((day + v['url']).encode()).hexdigest())
        cards, authors = [], set()
        for video in candidates:
            if video['author'] in authors:
                continue
            authors.add(video['author'])
            angle = angles[video['author']]
            uid = hashlib.sha256(video['url'].encode()).hexdigest()[:12]
            cards.append({
                'id': f'{day}:{uid}', 'url': video['url'], 'author': video['author'],
                'title': video['title'], 'views': video['views'],
                'ratio': video['ratio_to_author_median'], 'posted': video.get('date'),
                'measured': library['generated'], **angle, 'selected_topic': None,
            })
            if len(cards) == 5:
                break
        if len(cards) < 5:
            raise ValueError('в библиотеке недостаточно рефов от пяти разных авторов')
        data = {'date': day, 'measured': library['generated'], 'cards': cards,
                'note': 'Подборка из библиотеки. Дата замера указана; объяснения — гипотезы, а не гарантия охвата.'}
        _save(path, data)
        return data


def _card(folder: Path, item_id: str) -> tuple[Path, dict, dict]:
    match = re.fullmatch(r'(\d{4}-\d{2}-\d{2}):[0-9a-f]{12}', item_id)
    if not match:
        raise ValueError('неверный реф')
    path = folder / f'{_day(match[1])}.json'
    if not path.is_file():
        raise ValueError('подборка не найдена')
    data = json.loads(path.read_text())
    card = next((c for c in data['cards'] if c['id'] == item_id), None)
    if card is None:
        raise ValueError('реф не найден')
    return path, data, card


def select(item_id: str, topic: int, *, root: Path = ROOT) -> dict:
    with _locked(root) as folder:
        path, data, card = _card(folder, item_id)
        if isinstance(topic, bool) or not 0 <= topic < len(card['topics']):
            raise ValueError('выбери одну из трёх тем')
        # Один снятый сюжет сохраняем неизменным: повтор кнопки не создаёт дубль.
        if card['selected_topic'] is not None and card['selected_topic'] != topic:
            raise ValueError('для этого рефа уже выбрана другая снятая тема')
        if card['selected_topic'] is None:
            card['selected_topic'] = topic
            card['selected_at'] = datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).isoformat(timespec='seconds')
            _save(path, data)
        return {'ok': True, 'upload_url': '/inbox?recipe=' + quote(item_id, safe=''), 'context': context_from(card)}


def context_from(card: dict) -> dict:
    selected = card['selected_topic']
    if selected is None:
        raise ValueError('сначала выбери снятую тему')
    return {'id': card['id'], 'topic': card['topics'][selected], 'reference': card['url'],
            'author': card['author'], 'mechanism': card['mechanism']}


def context(item_id: str, *, root: Path = ROOT) -> dict:
    with _locked(root) as folder:
        _, _, card = _card(folder, item_id)
        return context_from(card)


def comment(item_id: str, text: str, *, root: Path = ROOT) -> dict:
    """Её комментарий к рефу дня (18.11: «давать свои комментарии… неподходящие рефы»). Хранится в карточке дня."""
    text = text.strip()
    if not text:
        raise ValueError('пустой комментарий')
    with _locked(root) as folder:
        path, data, card = _card(folder, item_id)
        row = {'time': datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).isoformat(timespec='seconds'), 'text': text}
        card.setdefault('comments', []).append(row)
        _save(path, data)
        return row
