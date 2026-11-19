"""Проверка фото карусели кодом (t-photo-checks-code): повтор кадра (в этой и в других каруселях), тёмное, мелкое, отклонённое.
Запуск: engine/remotion/.venv/bin/python tools/photo_check.py <папка карусели> [--json]   → qa/photos.json, код 1 при блокерах.
Картинки берутся из html/*.html (src="file://…"), шрифты и svg пропускаются. Хэш — dHash 8×8, повтор при расстоянии ≤ 6.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageStat

CAROUSELS = Path(__file__).resolve().parent.parent / "projects/dadaria-reels/carousels"
IMG = re.compile(r'(?:src="|url\([\'"]?)file://([^"\')]+\.(?:jpe?g|png|webp|heic|avif))', re.I)
SKIP = ("/fonts/", "claude", "logo", "icon", "sticker")


def images(folder: Path) -> dict[str, list[str]]:
    """{путь картинки: [слайды]} по html текущей сборки."""
    out: dict[str, list[str]] = {}
    for h in sorted((folder / "html").glob("*.html")):
        for p in IMG.findall(h.read_text(errors="ignore")):
            if not any(s in p.lower() for s in SKIP):
                out.setdefault(p, []).append(h.stem)
    return out


def dhash(p: str) -> int | None:
    try:
        im = Image.open(p).convert("L").resize((9, 8))
    except Exception:
        return None
    px = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    return sum(1 << i for i in range(64) if px[(i // 8) * 9 + i % 8] > px[(i // 8) * 9 + i % 8 + 1])


def check(folder: Path) -> dict:
    folder = Path(folder).resolve()
    mine = images(folder)
    rej = set()
    rf = folder / "rejected-assets.json"
    if rf.is_file():
        rej = {Path(r.get("file", "")).stem for r in json.loads(rf.read_text()).get("rejected", [])}
    # 20.11 баг: её ✕ из «Фото: выбери» (knowledge/photo-pick.json) лежали в 07 копиями src/IMG_0235.jpg — по имени не ловилось.
    # Сверяем по кадру (dHash), так ловятся копии, пережатые и переименованные.
    her_no: list[tuple[int, str]] = []
    her_yes: set[str] = set()
    try:
        pool = CAROUSELS.parent / "media/photo-pool"
        pick = json.loads((CAROUSELS.parents[2] / "knowledge/photo-pick.json").read_text())
        her_yes = {Path(x).name for x in pick.get("picked", [])}
        for name in pick.get("rejected", []):
            h0 = dhash(str(pool / name))
            if h0 is not None:
                her_no.append((h0, name))
    except (OSError, ValueError):
        pass
    others: list[tuple[int, str, str]] = []
    for f in CAROUSELS.iterdir():
        if f.is_dir() and f != folder and f.name[:2].isdigit():
            for p in images(f):
                h = dhash(p)
                if h is not None:
                    others.append((h, f.name, p))
    rows, blockers, seen = [], [], []
    for p, slides in mine.items():
        r = dict(file=p, slides=slides, problems=[])
        h = dhash(p) if Path(p).is_file() else None
        if not Path(p).is_file():
            r["warn"] = "файла нет (исходники убраны после выдачи?)"
        else:
            im = Image.open(p)
            lum = ImageStat.Stat(im.convert("L")).mean[0]
            if lum < 55:
                r["problems"].append(f"тёмное (яркость {lum:.0f}/255)")
            if max(im.size) < 1000:
                r["problems"].append(f"мелкое {im.size[0]}×{im.size[1]}")
            for h2, name, p2 in others:
                if bin(h ^ h2).count("1") <= 6:
                    r["problems"].append(f"повтор кадра из {name} ({Path(p2).name})"); break
            for h2, p2 in seen:
                if bin(h ^ h2).count("1") <= 6:
                    r["problems"].append(f"повтор внутри карусели ({Path(p2).name})"); break
            for h2, name in her_no:
                if Path(p).name in her_yes:  # её ✓ на этом файле важнее похожего ✕ (кадры одной серии)
                    break
                if h is not None and bin(h ^ h2).count("1") <= 4:
                    r["problems"].append(f"её ✕ в «Фото: выбери» ({name})"); break
            seen.append((h, p))
        if Path(p).stem in rej:
            r["problems"].append("отклонено ею (rejected-assets.json)")
        if len(slides) > 1:
            r["problems"].append(f"на нескольких слайдах: {', '.join(slides)}")
        rows.append(r)
        blockers += [f"слайд {','.join(slides)}: {x}" for x in r["problems"]]
    res = dict(folder=folder.name, photos=len(rows), blockers=blockers, rows=rows)
    (folder / "qa").mkdir(exist_ok=True)
    (folder / "qa/photos.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    res = check(folder)
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print(f"{res['folder']}: фото {res['photos']}, блокеров {len(res['blockers'])}")
        for b in res["blockers"]:
            print(" -", b)
    sys.exit(1 if res["blockers"] else 0)
