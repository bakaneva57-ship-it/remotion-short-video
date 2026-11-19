#!/usr/bin/env python3
"""Поиск её видео/фото в медиатеке «Фото» по меткам самого «Фото» (ноутбук, пляж…): только чтение базы, без установок.
Использование: python3 tools/photos_find.py <слово> [--video] [--limit 20]  → дата, длина, путь к оригиналу."""
import argparse
import sqlite3
import struct
import uuid
from pathlib import Path

LIB = Path.home() / "Pictures/Photos Library.photoslibrary"


def matching_assets(words):
    """UUID файлов с совпадением по меткам локального поиска «Фото»."""
    query = (
        "select distinct a.uuid_0, a.uuid_1 from groups g "
        "join ga on ga.groupid=g.rowid join assets a on a.rowid=ga.assetid "
        "where g.normalized_string like ? or g.content_string like ?"
    )
    with sqlite3.connect((LIB / 'database/search/psi.sqlite').as_uri() + '?mode=ro', uri=True) as db:
        return {
            str(uuid.UUID(bytes=struct.pack('<qq', u0, u1))).upper()
            for word in words
            for u0, u1 in db.execute(query, (f'%{word.lower()}%', f'%{word}%'))
        }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("word")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--limit", type=int, default=20)
    a = ap.parse_args()
    uu = sorted(matching_assets([a.word]))
    db = sqlite3.connect(f"file:{LIB}/database/Photos.sqlite?mode=ro", uri=True)
    out = []
    for i in range(0, len(uu), 500):
        part = uu[i:i + 500]
        q = (f"select ZUUID, ZDIRECTORY, ZFILENAME, ZKIND, ZDURATION, datetime(ZDATECREATED+978307200,'unixepoch') from ZASSET "
             f"where ZTRASHEDSTATE=0 and ZUUID in ({','.join('?' * len(part))})")
        out += db.execute(q, part).fetchall()
    out = [r for r in out if not a.video or r[3] == 1]
    out.sort(key=lambda r: r[5], reverse=True)
    for u, d, f, k, dur, dt in out[:a.limit]:
        p = LIB / "originals" / d / f
        print(f"{dt}  {'видео ' + format(dur, '.0f') + ' с' if k == 1 else 'фото'}  {'есть' if p.exists() else 'в iCloud'}  {p}")
    print(f"всего: {len(out)}")


if __name__ == "__main__":
    main()
