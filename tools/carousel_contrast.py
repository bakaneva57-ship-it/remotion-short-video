#!/usr/bin/env python3
"""Измерить фон под реальными буквами: normal.png background.png ranges.json → JSONконтраста строк."""
from __future__ import annotations
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image

THRESHOLD = 4.5
MAX_BAD_FRACTION = 0.15

def luminance(rgb):
    v = np.asarray(rgb, dtype=np.float64) / 255
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return v @ np.array([0.2126, 0.7152, 0.0722])

def measure(normal: Path, background: Path, ranges: list[dict]) -> dict:
    a = np.array(Image.open(normal).convert('RGB'), dtype=np.int16)
    b = np.array(Image.open(background).convert('RGB'), dtype=np.int16)
    rows = []
    for r in ranges:
        x0, y0 = max(0, int(r['x'])), max(0, int(r['y']))
        x1, y1 = min(a.shape[1], int(np.ceil(r['right']))), min(a.shape[0], int(np.ceil(r['bottom'])))
        fg = np.asarray(r['color'][:3])
        normal_crop, bg = a[y0:y1, x0:x1], b[y0:y1, x0:x1]
        mask = (np.max(np.abs(normal_crop - fg), axis=-1) <= 32) & (np.max(np.abs(normal_crop - bg), axis=-1) > 30)
        count = int(mask.sum())
        if count:
            back = luminance(bg[mask]); front = float(luminance(fg))
            ratio = (np.maximum(front, back) + 0.05) / (np.minimum(front, back) + 0.05)
            bad = float((ratio < THRESHOLD).mean()); p10 = float(np.percentile(ratio, 10))
        else:
            bad, p10 = 1.0, 1.0
        rows.append({'text': r['text'][:70], 'font_size': r['fontSize'], 'pixels': count,
                     'p10_ratio': round(p10, 2), 'bad_fraction': round(bad, 3),
                     'passed': count >= 4 and bad <= MAX_BAD_FRACTION})
    return {'passed': bool(rows) and all(r['passed'] for r in rows), 'threshold': THRESHOLD,
            'max_bad_fraction': MAX_BAD_FRACTION, 'lines': rows}

if __name__ == '__main__':
    normal, background, ranges = map(Path, sys.argv[1:4])
    print(json.dumps(measure(normal, background, json.loads(ranges.read_text())), ensure_ascii=False))
