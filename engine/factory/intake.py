"""Приёмка исходников (knowledge/architecture/intake-v0.1.md): новые / уже в ролике / её копия / в облаке + раскладка новых по роликам."""
from __future__ import annotations

import json
import os
import re
import sqlite3
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from .paths import FACTORY, PROJECTS

VIDEO_EXT = {".mov", ".mp4", ".m4v"}
CAM = re.compile(r"(?<![A-Za-z0-9])(?:IMG_\d{4}|VID_\d{4,8}|C\d{4})(?!\d)", re.I)  # IMG_0131, Sony C3180; не «copy_0416…»
PHOTOS_DB = Path.home() / "Pictures/Photos Library.photoslibrary/database/Photos.sqlite"
APPLE_EPOCH = 978307200


def _cam(name: str) -> str | None:
    m = CAM.search(name)
    return m.group(0).upper() if m else None


def used_index() -> dict[str, str]:
    """Имя камеры → где использовано (название ролика из паспорта или «лежит в проекте: путь»)."""
    idx: dict[str, str] = {}
    for p in PROJECTS.glob("*/videos/*/PASSPORT.md"):
        text = p.read_text(errors="ignore")
        title = text.splitlines()[0].lstrip("# ").strip() if text else p.parent.name
        where = f"{p.parents[2].name}/{p.parent.name} — {title}"
        for m in CAM.finditer(text):
            idx.setdefault(m.group(0).upper(), where)
        for a, b in re.findall(r"IMG_(\d{4})\s*[…–-]\s*(?:IMG_)?(\d{4})", text):  # диапазон «IMG_0121…0130»
            for n in range(int(a), int(b) + 1):
                idx.setdefault(f"IMG_{n:04d}", where)
    for root in (FACTORY / "engine/remotion/data", *PROJECTS.glob("*/media")):
        for f in root.rglob("*"):
            c = _cam(f.name)
            if c and c not in idx:
                idx[c] = f"лежит в проекте: {f.relative_to(FACTORY).parent}"
    return idx


def _dataless(f: Path) -> bool:
    try:
        return bool(os.stat(f).st_flags & 0x40000000)  # SF_DATALESS: только в iCloud
    except OSError:
        return True


def _probe(f: Path) -> tuple[datetime | None, float]:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags=creation_time,com.apple.quicktime.creationdate",
                        "-of", "json", str(f)], capture_output=True, text=True)
    fmt = json.loads(r.stdout or "{}").get("format", {})
    tags = fmt.get("tags", {})
    raw = tags.get("com.apple.quicktime.creationdate") or tags.get("creation_time")
    when = None
    if raw:
        try:
            when = datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
        except ValueError:
            pass
    return when or datetime.fromtimestamp(f.stat().st_mtime), float(fmt.get("duration") or 0)


def from_folder(paths: list[str]) -> list[dict[str, Any]]:
    out = []
    for s in paths:
        p = Path(s).expanduser()
        files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.suffix.lower() in VIDEO_EXT)
        for f in files:
            item = {"file": f.name, "path": str(f), "cam": _cam(f.name), "when": None, "dur": None, "cloud": _dataless(f)}
            if not item["cloud"]:
                w, d = _probe(f)
                item["when"], item["dur"] = w, d
            out.append(item)
    return out


def from_photos(since: str, until: str | None) -> list[dict[str, Any]]:
    a = datetime.fromisoformat(since)
    b = datetime.fromisoformat(until) + timedelta(days=1) if until else datetime.now() + timedelta(days=1)
    con = sqlite3.connect(f"file:{PHOTOS_DB}?mode=ro", uri=True)
    rows = con.execute("SELECT a.ZDATECREATED, a.ZDURATION, b.ZORIGINALFILENAME, a.ZFILENAME, a.ZDIRECTORY FROM ZASSET a "
                       "LEFT JOIN ZADDITIONALASSETATTRIBUTES b ON b.ZASSET = a.Z_PK WHERE a.ZKIND = 1 AND a.ZTRASHEDSTATE = 0 "
                       "AND a.ZDATECREATED BETWEEN ? AND ? ORDER BY a.ZDATECREATED",
                       (a.timestamp() - APPLE_EPOCH, b.timestamp() - APPLE_EPOCH)).fetchall()
    out = []
    lib = PHOTOS_DB.parents[1] / "originals"
    for ts, dur, orig, fname, d in rows:
        f = lib / (d or "") / fname
        out.append({"file": orig or fname, "path": f"Фото: {orig or fname}", "cam": _cam(orig or ""), "cloud": not f.is_file(),
                    "when": datetime.fromtimestamp(ts + APPLE_EPOCH), "dur": float(dur or 0)})
    return out


def classify(items: list[dict[str, Any]], idx: dict[str, str], skip: set[str]) -> None:
    for it in items:
        it["status"] = "новое"
        if it["cam"] and it["cam"] in skip:
            it["status"] = "её отметка: не брать"
        elif it["cam"] and it["cam"] in idx:
            it["status"] = f"в работе: {idx[it['cam']]}"
        elif str(PROJECTS) in it["path"]:
            it["status"] = "рабочий файл проекта"
    # её копии из «Фото» (copy_…, подрезанные): та же длина ±3 с, снято в пределах 40 мин от оригинала с именем камеры
    named = [x for x in items if x["cam"] and x["when"]]
    for it in items:
        if it["cam"] or not it["when"] or not it["dur"]:
            continue
        twin = next((x for x in named if abs(x["dur"] - it["dur"]) <= 3 and abs((x["when"] - it["when"]).total_seconds()) <= 2400), None)
        if twin:
            it["status"] = f"её копия {twin['cam']}" + (" (смонтировано ею)" if twin["status"] != "новое" else "")


def group_new(items: list[dict[str, Any]], gap_min: float = 3) -> list[list[dict[str, Any]]]:
    """Новые подряд с паузой ≤ gap_min — один ролик (дубли); длинное ≥ 60 с всегда начинает свой ролик."""
    groups: list[list[dict[str, Any]]] = []
    prev = None
    for it in sorted((x for x in items if x["status"] == "новое" and x["when"]), key=lambda x: x["when"]):
        end = prev["when"] + timedelta(seconds=prev["dur"] or 0) if prev else None
        if not groups or (it["when"] - end) > timedelta(minutes=gap_min) or (it["dur"] or 0) >= 60:
            groups.append([])
        groups[-1].append(it)
        prev = it
    return groups


def run(paths: list[str], photos: str | None) -> dict[str, Any]:
    from . import events as E
    items = from_folder(paths) if paths else []
    if photos:
        since, _, until = photos.partition("..")
        items += from_photos(since, until or None)
    skip = {c for e in E.find("decision.recorded") if e["data"].get("kind") == "intake_skip" for c in e["data"].get("cams", [])}
    classify(items, used_index(), skip)
    groups = group_new(items)
    for i, g in enumerate(groups, 1):
        for it in g:
            it["reel"] = i
    return {"items": items, "groups": groups}
