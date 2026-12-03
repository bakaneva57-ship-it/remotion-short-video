#!/usr/bin/env python3
"""Штатная сборка карусели 11 из фото-версии."""
from pathlib import Path
from runpy import run_path

if __name__ == '__main__':
    run_path(str(Path(__file__).with_name('build-photo-version.py')), run_name='__main__')
