#!/usr/bin/env python3
"""Совместимая обёртка для полного анализа голосового сегмента до микса и проверки мастера после экспорта."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'engine'))
from factory.audio_channels import analyze, filter_for, gate, fix

def balance_filter(src, *, seconds=None):
    return filter_for(src)  # экспорт никогда не ограничиваем первыми60секундами

def check_channels(src):
    return analyze(src)
