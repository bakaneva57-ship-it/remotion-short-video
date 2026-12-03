#!/usr/bin/env python3
"""Штатная точка входа для сборки карусели 10."""

import sys
from pathlib import Path

from src.build import D, build_story10, slides


if __name__ == '__main__':
    args = [arg for arg in sys.argv[1:] if arg != '--html-only']
    target = Path(args[0]).resolve() if args else D
    build_story10(target, slides, html_only='--html-only' in sys.argv[1:])
