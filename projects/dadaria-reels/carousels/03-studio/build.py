#!/usr/bin/env python3
"""Точка входа для сборки карусели 03."""
from pathlib import Path
from runpy import run_path


if __name__ == '__main__':
    run_path(str(Path(__file__).resolve().parent / 'src/build.py'), run_name='__main__')
