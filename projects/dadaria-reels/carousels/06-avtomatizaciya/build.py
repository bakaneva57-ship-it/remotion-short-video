#!/usr/bin/env python3
"""Сборка карусели 06. С --html-only обновляются исходники слайдов."""
import argparse
import json
from pathlib import Path

from src.build import B, D, build, items

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, default=D)
    parser.add_argument('--html-only', action='store_true')
    args = parser.parse_args()
    target = args.output.resolve()
    if args.html_only:
        html_dir = target / 'html'
        html_dir.mkdir(parents=True, exist_ok=True)
        structure = []
        for i, (page, step) in enumerate(items, 1):
            (html_dir / f'{i:02d}.html').write_text(
                '<!doctype html><meta charset="utf-8"><style>' + B.CSS + '</style>' + page,
                encoding='utf-8',
            )
            structure.append({'file': f'{i:02d}.png', 'step': step})
        (target / 'structure.json').write_text(
            json.dumps({'slides': structure}, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
        )
    else:
        build(target, items, __doc__)
