#!/usr/bin/env python3
"""Локальный индекс «Фото» и подбор по фразе, месяцу и присутствию автора."""
import argparse
from datetime import datetime
import json
import re
import sqlite3
from tempfile import NamedTemporaryFile
from pathlib import Path

from photos_find import LIB, matching_assets

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / 'projects/dadaria-reels/media/photo-pool'
INDEX = ROOT / '.cache/gallery-index/photos.jsonl'
AUTHOR_PERSON = 28579  # Персона автора в этой медиатеке «Фото», см. CHANGELOG 19.11.
SEASONS = {
    'лето': (6, 7, 8),
    'зим': (12, 1, 2),
    'осен': (9, 10, 11),
    'весн': (3, 4, 5),
}
MONTHS = ('январ', 'феврал', 'март', 'апрел', 'ма[йяе]', 'июн', 'июл',
          'август', 'сентябр', 'октябр', 'ноябр', 'декабр')
TOPICS = {
    'плойк': ('игровая приставка', 'PlayStation', 'game controller'),
    'ноутбук': ('ноутбук', 'laptop'),
    'кафе': ('кафе', 'coffee shop'),
    'пляж': ('пляж', 'beach'),
}
REJECTED = ROOT / 'knowledge/formats/carousels/rejected-photos.json'


def refresh_index():
    query = """
        SELECT a.ZUUID, a.ZDIRECTORY, a.ZFILENAME, x.ZORIGINALFILENAME,
               datetime(a.ZDATECREATED + 978307200 + coalesce(
                   nullif(x.ZTIMEZONEOFFSET, 0), nullif(x.ZINFERREDTIMEZONEOFFSET, 0), 0
               ), 'unixepoch'),
               a.ZLATITUDE, a.ZLONGITUDE, face.ZASSETFORFACE IS NOT NULL
        FROM ZASSET a
        LEFT JOIN ZADDITIONALASSETATTRIBUTES x ON x.Z_PK = a.ZADDITIONALATTRIBUTES
        LEFT JOIN (
            SELECT DISTINCT ZASSETFORFACE FROM ZDETECTEDFACE
            WHERE ZPERSONFORFACE = ?
        ) face ON face.ZASSETFORFACE = a.Z_PK
        WHERE a.ZKIND = 0 AND a.ZTRASHEDSTATE = 0 AND coalesce(a.ZHIDDEN, 0) = 0
    """
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect((LIB / 'database/Photos.sqlite').as_uri() + '?mode=ro', uri=True) as db:
        with NamedTemporaryFile(mode='w', dir=INDEX.parent, encoding='utf-8', delete=False) as output:
            for uid, directory, file, original, taken, lat, lon, author in db.execute(query, (AUTHOR_PERSON,)):
                location = None
                if lat is not None and lon is not None and abs(lat) <= 90 and abs(lon) <= 180:
                    location = {'latitude': lat, 'longitude': lon}
                local = LIB / 'originals' / directory / file if directory and file else None
                record = {'uuid': uid, 'file': original or file, 'taken': taken,
                          'month': taken[:7] if taken else None, 'location': location,
                          'author_face': bool(author), 'path': str(local) if local else None}
                output.write(json.dumps(record, ensure_ascii=False) + '\n')
    Path(output.name).replace(INDEX)


def shortlist(phrase, month, face, limit, topics=()):
    terms = set(re.findall(r'\w+', phrase.casefold()))
    months = {m for stem, season in SEASONS.items()
              if any(term.startswith(stem) for term in terms) for m in season}
    named_months = {index for index, stem in enumerate(MONTHS, 1)
                    if any(re.match(stem, term) for term in terms)}
    if named_months:
        months = named_months
    years = {term for term in terms if re.fullmatch(r'(?:19|20)\d{2}', term)}
    keywords = list(topics) or [word for stem, words in TOPICS.items()
                                if any(term.startswith(stem) for term in terms) for word in words]
    tagged = matching_assets(keywords) if keywords else set()
    rejected = {Path(name).stem.casefold() for name in json.loads(REJECTED.read_text())}
    rows = []
    by_name = {}
    with INDEX.open() as source:
        for line in source:
            row = json.loads(line)
            name = Path(row['file'] or '').stem.casefold()
            if not name or name in rejected:
                continue
            by_name.setdefault(name, []).append(row)
            if row['uuid'] in tagged or not keywords:
                rows.append(dict(row, match='метка «Фото»' if keywords else 'дата'))

    catalog = POOL / 'pool.json'
    for item in json.loads(catalog.read_text()) if catalog.is_file() else ():
        name = Path(item['file']).stem.casefold()
        if name in rejected or not (POOL / item['file']).is_file():
            continue
        taken = item.get('съёмка')
        try:
            parsed = datetime.fromisoformat(taken)
        except (TypeError, ValueError):
            continue
        sources = [row for row in by_name.get(name, []) if (row['taken'] or '')[:10] == taken[:10]]
        source = sources[0] if len(sources) == 1 else {}
        face_state = source.get('author_face')
        if not item.get('есть_лицо'):
            face_state = False
        if item['file'].startswith(('gallery-1119/', '../selfies-1118/')):
            face_state = True
        semantic = source.get('uuid') in tagged
        rows.append({'uuid': source.get('uuid'), 'file': item['file'], 'taken': taken,
                     'month': parsed.strftime('%Y-%m'), 'location': source.get('location'),
                     'author_face': face_state, 'path': str((POOL / item['file']).resolve()),
                     'match': 'метка «Фото»' if semantic else 'проверенный пул, по дате'})

    def eligible(row):
        date = row['month']
        return (date and (not month or date.startswith(month))
                and (not years or date[:4] in years)
                and (not months or int(date[5:7]) in months)
                and (face is None or row['author_face'] is face))

    def priority(row):
        path = row['path']
        return (row['match'] == 'метка «Фото»', bool(path and Path(path).is_file()),
                bool(path and path.startswith(str(POOL.parent))), row['taken'])

    rows = [row for row in rows if eligible(row)]
    rows.sort(key=priority, reverse=True)
    result = []
    seen = set()
    for row in rows:
        key = row['uuid'] or (Path(row['file']).stem.casefold(), row['taken'])
        if key not in seen:
            result.append(row)
            seen.add(key)
        if len(result) == limit:
            break
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phrase', nargs='?', default='')
    parser.add_argument('--refresh', action='store_true', help='пересобрать локальный индекс')
    parser.add_argument('--month', help='месяц YYYY-MM или год YYYY')
    parser.add_argument('--face', choices=['author', 'without-author'])
    parser.add_argument('--topic', action='append', default=[], help='дополнительная метка поиска «Фото»')
    parser.add_argument('--limit', type=int, default=12)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error('--limit должен быть положительным')
    if args.month and not re.fullmatch(r'\d{4}(-(?:0[1-9]|1[0-2]))?', args.month):
        parser.error('--month: YYYY-MM или YYYY')
    if args.refresh or not INDEX.is_file():
        refresh_index()
    if args.phrase or args.month or args.face or args.topic:
        face = None if args.face is None else args.face == 'author'
        print(json.dumps(shortlist(args.phrase, args.month, face, args.limit, args.topic),
                         indent=2, ensure_ascii=False))
    else:
        print(INDEX)


if __name__ == '__main__':
    main()
