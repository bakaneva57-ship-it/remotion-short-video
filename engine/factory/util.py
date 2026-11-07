"""Общие помощники пакета factory: латиница для id (slug), путь от корня дома, время файла, картинка в base/images,
файл только в iCloud (in_cloud; им пользуется и tools/footage.py), секреты из Связки ключей (secret)."""
from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path

from .paths import FACTORY, IMAGES_DIR

TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
              ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u",
               "f", "h", "ts", "ch", "sh", "sch", "", "y", "", "e", "yu", "ya"]))


VIDEO_EXT = {".mov", ".mp4", ".m4v"}
# Длинное видео (вкладка YouTube, architecture/youtube-tab-v0.1.md): ≤ 720p, субтитры площадки вместо GigaAM, читалка 1 к/с.
# Тот же порог у tools/moodboard.py (LONG_S): он сам выбирает режим по длительности.
LONG_VIDEO_S = 180
SF_DATALESS = 0x40000000


def in_cloud(f: Path) -> bool:
    """Файл iCloud не скачан: флаг dataless или на диске меньше половины размера (чтение такого файла зависает)."""
    st = os.lstat(f)
    return bool(st.st_flags & SF_DATALESS) or st.st_blocks * 512 < st.st_size // 2


def slug(text: str, limit: int = 48) -> str:
    s = "".join(TR.get(ch, ch) for ch in text.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:limit].strip("-") or "x"


def rel(p: Path) -> str:
    """Путь от корня дома (так пути пишутся в событиях)."""
    return str(Path(p).relative_to(FACTORY))


def mtime_iso(p: Path) -> str:
    return datetime.fromtimestamp(Path(p).stat().st_mtime).astimezone().isoformat(timespec="seconds")


def copy_image(src: Path, dst_rel: str, max_side: int = 512) -> str | None:
    """Скопировать картинку в base/images (длинная сторона ≤ max_side). Возвращает путь от base/ или None, если нет файла.
    Уже скопированное не перезаписывается (база только пополняется)."""
    if not src.exists():
        return None
    dst = IMAGES_DIR / dst_rel
    if not dst.exists():
        from PIL import Image
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src) as im:
            im.thumbnail((max_side, max_side))
            if dst.suffix.lower() in (".jpg", ".jpeg"):
                im.convert("RGB").save(dst, quality=85)
            else:
                im.save(dst)
    return f"images/{dst_rel}"


# Ключи платных сервисов: сначала переменная окружения, иначе Связка ключей macOS (решение пользователя 4.11).
# В файлы и git ключи не пишутся никогда. Положить ключ: security add-generic-password -U -a "$USER" -s content-factory-<имя> -w '<ключ>'
KEYCHAIN = {"APIFY_TOKEN": "content-factory-apify", "INSTAGRAM_TOKEN": "content-factory-instagram"}


def secret(name: str) -> str | None:
    if os.environ.get(name):
        return os.environ[name]
    service = KEYCHAIN.get(name)
    if not service:
        return None
    import subprocess
    r = subprocess.run(["security", "find-generic-password", "-s", service, "-w"], capture_output=True, text=True)
    return r.stdout.strip() or None if r.returncode == 0 else None
