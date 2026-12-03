"""Запись снимков состояния Студии и замки для операций чтение → запись."""
from __future__ import annotations

import fcntl
import os
import tempfile
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
from stat import S_IMODE


@contextmanager
def file_lock(path: Path, flags: int = fcntl.LOCK_EX):
    lock = path.with_name(f".{path.name}.lock")
    with lock.open("a") as handle:
        fcntl.flock(handle, flags)
        yield


def serialized(path_for):
    """Держать замок на всём синхронном обработчике, включая первое чтение."""
    def decorate(func):
        @wraps(func)
        def wrapped(*args, **kwargs):
            path = path_for(*args, **kwargs)
            with file_lock(path):
                return func(*args, **kwargs)
        return wrapped
    return decorate


@contextmanager
def replacement(path: Path):
    """Временный файл рядом с целью. Старый снимок виден до успешной замены."""
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.stem}-", suffix=path.suffix)
    tmp = Path(name)
    os.close(fd)
    try:
        yield tmp
        if path.exists():
            tmp.chmod(S_IMODE(path.stat().st_mode))
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def atomic_text(path: Path, content: str, *, encoding: str = "utf-8") -> None:
    with replacement(path) as tmp:
        tmp.write_text(content, encoding=encoding)


def atomic_bytes(path: Path, content: bytes) -> None:
    with replacement(path) as tmp:
        tmp.write_bytes(content)


def append_line(path: Path, line: str) -> None:
    with file_lock(path):
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line)
