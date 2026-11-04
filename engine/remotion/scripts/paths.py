"""Единственное место, где записаны пути завода. Скрипты берут пути отсюда, а не пишут их сами.

Структура (подробно: ~/content-factory/CLAUDE.md):
  FACTORY    ~/content-factory            дом: git, документы, проекты
  ENGINE     FACTORY/engine/remotion      этот Remotion-проект (src, scripts, public)
  KNOWLEDGE  FACTORY/knowledge            правила, приёмы, ошибки, роадмап, хроника
  PROJECTS   FACTORY/projects             видео-проекты: паспорта, партитуры, мудборды, media/ (исходники, вне git)
  LIBRARY    FACTORY/library              общая медиатека: refs/, past-experience/, persona/, fonts/ (вне git)
  ARCHIVE    FACTORY/archive              старые копии и прототипы (вне git)
  BASE       FACTORY/base                 База завода: журнал событий + картинки (свой приватный git-репозиторий)
  CACHE      FACTORY/.cache               производное: индекс базы SQLite, векторы (вне git, пересобирается)
  WORK       ENGINE/work                  временные файлы скриптов (листы, промежуточные кадры), вне git; вместо /tmp
  RENDERS    ~/Movies/Ролики              готовые рендеры и черновики (локально; ярлык FACTORY/renders)
  EXCHANGE   iCloud Drive/Монтаж-обмен    обмен с телефоном: входящие/ и готовые/
  DESKTOP_MEDIA ~/Desktop/монтаж          архив исходников законченных проектов (iCloud; брать по запросу)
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
LIBRARY = FACTORY / "library"
ARCHIVE = FACTORY / "archive"
BASE = _env("BASE", FACTORY / "base")
CACHE = _env("CACHE", FACTORY / ".cache")
WORK = _env("WORK", ENGINE / "work")  # временные файлы скриптов (вне git), вместо /tmp
RENDERS = _env("RENDERS", HOME / "Movies/Ролики")
EXCHANGE = _env("EXCHANGE", HOME / "Library/Mobile Documents/com~apple~CloudDocs/Монтаж-обмен")
DESKTOP_MEDIA = _env("DESKTOP_MEDIA", HOME / "Desktop/монтаж")

if __name__ == "__main__":
    for k in ("FACTORY", "ENGINE", "KNOWLEDGE", "PROJECTS", "LIBRARY", "ARCHIVE", "BASE", "CACHE", "WORK", "RENDERS", "EXCHANGE", "DESKTOP_MEDIA"):
        print(f"{k}={globals()[k]}")
