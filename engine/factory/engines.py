"""Справочник движков Студии: движок = технология, которой сделана картинка (решение пользователя 4.11.2026,
knowledge/rules/studio-ui.md). Студия → движок → стили → стиль.

`absorbs` — старые группы стилей из Базы (engine:real, engine:mult), которые показываются внутри движка, пока раскладка
не проверена пользователем; после проверки стили переносятся событиями-исправлениями (supersedes) и `absorbs` убирается.
`projects` — проекты, сделанные на этом движке (для строки «проекты на движке»).
"""
from __future__ import annotations

from typing import Any

ENGINES: list[dict[str, Any]] = [
    {"id": "engine:motion", "name": "Motion", "status": "работает",
     "how": "Картинку рисует код: моушен-графика, плашки, подписи и вставки поверх видео. Каждый кадр собирает программа, "
            "поэтому любой элемент можно сдвинуть и повторить.",
     "tools": ["Remotion"], "absorbs": ["engine:real", "engine:mult"],
     "projects": ["project:dadaria-reels", "project:kurchanov", "project:vlad", "project:reels-church", "project:avtomontazh-reel",
                  "project:crypto-test", "project:kids-max", "project:mult-reels", "project:busan", "project:first-tests",
                  "project:roliki-po-refam", "project:vystuplenie-youtube"]},
    {"id": "engine:neuro", "name": "Нейро", "status": "зазор",
     "how": "Видео и мультики генерируют нейросети по своим алгоритмам, а мы пишем задания, отбираем лучшее и собираем ролик. "
            "Каждая генерация платная — только после «да».",
     "tools": ["Kling", "Seedance", "Gemini"], "absorbs": [],
     "projects": ["project:what-if"]},
    {"id": "engine:3d", "name": "3D", "status": "работает",
     "how": "Сцены и персонажи строятся в 3D и рендерятся в Blender; звук, подписи и склейки добавляются кодом.",
     "tools": ["Blender", "Remotion"], "absorbs": [],
     "projects": ["project:vibe-reel", "project:lift-reel", "project:blender-dialog"]},
]


def engine_of(style_engine: str) -> str | None:
    """Движок, в котором показывается стиль с записанным в Базе движком `style_engine`."""
    for e in ENGINES:
        if style_engine == e["id"] or style_engine in e["absorbs"]:
            return e["id"]
    return None


def get(engine_id: str) -> dict[str, Any] | None:
    return next((e for e in ENGINES if e["id"] == engine_id), None)
