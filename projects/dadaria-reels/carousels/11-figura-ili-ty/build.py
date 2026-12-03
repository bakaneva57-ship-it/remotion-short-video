#!/usr/bin/env python3
"""Штатная точка входа для сборки карусели 11."""
from pathlib import Path
from runpy import run_path

if __name__ == '__main__':
    run_path(str(Path(__file__).with_name('src') / 'build-photo-version.py'), run_name='__main__')
