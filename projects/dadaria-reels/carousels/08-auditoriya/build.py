#!/usr/bin/env python3
"""Штатная точка входа для сборки карусели 08."""

import sys
from pathlib import Path

from src.build import D, __doc__ as description, build, items

if __name__ == '__main__':
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D
    build(target, items, description)
