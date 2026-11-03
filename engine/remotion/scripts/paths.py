"""Единственное место, где записаны пути завода. Скрипты берут пути отсюда, а не пишут их сами.

Структура (подробно: ~/content-factory/CLAUDE.md):
  FACTORY    ~/content-factory            дом: git, документы, проекты
  ENGINE     FACTORY/engine/remotion      этот Remotion-проект (src, scripts, public)
  KNOWLEDGE  FACTORY/knowledge            правила, приёмы, ошибки, роадмап, хроника
  PROJECTS   FACTORY/projects             видео-проекты: паспорта, партитуры, мудборды
  RENDERS    ~/Movies/Ролики              готовые рендеры и черновики (локально, вне iCloud)
  EXCHANGE   iCloud Drive/Монтаж-обмен    обмен с телефоном: входящие/ и готовые/
  DESKTOP_MEDIA ~/Desktop/монтаж          исходники и референсы пользователя (в iCloud)
Переопределить любой путь можно переменной окружения с тем же именем (FACTORY_RENDERS и т.д.).
"""
import os
from pathlib import Path


def _env(name: str, default: Path) -> Path:
    return Path(os.environ.get(f"FACTORY_{name}", str(default))).expanduser()


HOME = Path.home()
ENGINE = Path(__file__).resolve().parent.parent
FACTORY = _env("ROOT", ENGINE.parent.parent)
KNOWLEDGE = FACTORY / "knowledge"
PROJECTS = FACTORY / "projects"
RENDERS = _env("RENDERS", HOME / "Movies/Ролики")
EXCHANGE = _env("EXCHANGE", HOME / "Library/Mobile Documents/com~apple~CloudDocs/Монтаж-обмен")
DESKTOP_MEDIA = _env("DESKTOP_MEDIA", HOME / "Desktop/монтаж")

if __name__ == "__main__":
    for k in ("FACTORY", "ENGINE", "KNOWLEDGE", "PROJECTS", "RENDERS", "EXCHANGE", "DESKTOP_MEDIA"):
        print(f"{k}={globals()[k]}")
