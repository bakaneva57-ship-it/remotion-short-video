"""Пути завода для пакета factory: берутся из единственного источника engine/remotion/scripts/paths.py."""
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent / "remotion" / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from paths import (  # noqa: E402
    ARCHIVE,
    BASE,
    CACHE,
    ENGINE,
    EXCHANGE,
    FACTORY,
    KNOWLEDGE,
    LIBRARY,
    PROJECTS,
    RENDERS,
)

PYTHON = ENGINE / ".venv" / "bin" / "python"
EVENTS_DIR = BASE / "events"
IMAGES_DIR = BASE / "images"
STAGING_DIR = BASE / "staging"
SCHEMA_FILE = BASE / "schema" / "event.schema.json"
INDEX_FILE = CACHE / "base.sqlite"

__all__ = [
    "ARCHIVE", "BASE", "CACHE", "ENGINE", "EXCHANGE", "FACTORY", "KNOWLEDGE", "LIBRARY", "PROJECTS", "RENDERS",
    "PYTHON", "EVENTS_DIR", "IMAGES_DIR", "STAGING_DIR", "SCHEMA_FILE", "INDEX_FILE",
]
