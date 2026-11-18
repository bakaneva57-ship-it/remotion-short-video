#!/usr/bin/env python3
"""Тонкая обёртка над engine/factory/audio_channels.py для использования из tools/.

Обеспечивает совместимый API для etot_build.py и final_render.py:
  balance_filter(src) → "" | "pan=stereo|c0=cX|c1=cX"  (пусто — не трогать)
  check_channels(src) → dict с verdict/kind/detail и т.д.

Если случай «blocked» (каналы чередуются / только на части) — raises RuntimeError, не молчит.
"""
from __future__ import annotations
from pathlib import Path
import sys

# audio_channels.py лежит в engine/factory/; путь вычисляется от текущего файла (tools/)
_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent / "engine" / "factory"))

from audio_channels import filter_for as _filter_for, analyze  # noqa: E402


def balance_filter(src: Path | str, *, seconds: float = 60) -> str:
    """Возвращает pan-filter для -af или '' если не нужно.
    Поднимает RuntimeError если автоисправление невозможно (channel_swap / partial).
    """
    return _filter_for(str(src))


def check_channels(src: Path | str) -> dict:
    """Анализ баланса каналов (делегирует audio_channels.analyze)."""
    return analyze(str(src), seconds=60)
