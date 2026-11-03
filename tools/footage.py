"""Разбор исходников проекта: метаданные клипов, дубли « 2», «выходы» по паузам в съёмке, контактные листы.

Запуск (нужен Pillow из venv движка):
  engine/remotion/.venv/bin/python tools/footage.py <папка | входящие/<имя>> <папка_разбора> [--gap 30] [--cols 6]
  папка может быть путём или относительной к обмену iCloud (EXCHANGE из engine/remotion/scripts/paths.py).
  обычно разбор: projects/<проект>/footage/
Результат в папке разбора:
  footage.json   по клипу: имя, дата съёмки (местная), длительность, размер кадра, fps, GPS, устройство, выход, дубль
  FOOTAGE.md     таблица выходов и клипов, список дублей (что можно удалить после «да» пользователя)
  sheet-<NN>.jpg контактный лист выхода: кадр из середины каждого клипа, подпись «номер · время · длительность»
  frames/<клип>.jpg  полоска из 5 кадров клипа (10…90%) для подробного отбора (в git не идут)
Дубли: файл «X 2.ext» сравнивается побайтово с «X.ext»: SAME (точная копия), DIFF, NO_ORIGINAL, ORIGINAL_IN_CLOUD.
Ничего не удаляется. Файлы iCloud, которые ещё не скачаны, пропускаются (их чтение зависает); список — в FOOTAGE.md.
Выход = клипы подряд без паузы дольше --gap минут (обычно одно место или одна прогулка).
"""
import argparse
import filecmp
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine/remotion/scripts"))
from paths import EXCHANGE  # noqa: E402

VIDEO_EXT = {".mov", ".mp4", ".m4v"}
SF_DATALESS = 0x40000000
DUP = re.compile(r"^(?P<stem>.+) 2(?P<ext>\.\w+)$")
CELL_W, CELL_H, LABEL_H = 200, 356, 34
STRIP_H = 320


def in_cloud(f: Path) -> bool:
    """Файл iCloud не скачан: флаг dataless или на диске меньше половины размера (чтение такого файла зависает)."""
    st = os.lstat(f)
    return bool(st.st_flags & SF_DATALESS) or st.st_blocks * 512 < st.st_size // 2


def probe(f: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(f)],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    fmt, tags = d["format"], d["format"].get("tags", {})
    v = next((s for s in d["streams"] if s.get("codec_type") == "video"), {})
    num, den = (v.get("r_frame_rate") or "0/1").split("/")
    shot = tags.get("com.apple.quicktime.creationdate")
    if shot:
        when = datetime.fromisoformat(shot.replace("+0900", "+09:00").replace("Z", "+00:00"))
    elif tags.get("creation_time"):
        when = datetime.fromisoformat(tags["creation_time"].replace("Z", "+00:00"))
    else:
        when = datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc)
    gps = tags.get("com.apple.quicktime.location.ISO6709")
    lat = lon = None
    if gps:
        m = re.match(r"([+-]\d+\.\d+)([+-]\d+\.\d+)", gps)
        if m:
            lat, lon = float(m.group(1)), float(m.group(2))
    return {
        "file": f.name,
        "shot": when.isoformat(),
        "duration": round(float(fmt.get("duration", 0)), 2),
        "size_mb": round(int(fmt.get("size", 0)) / 1e6, 1),
        "codec": v.get("codec_name"),
        "fps": round(int(num) / max(int(den), 1), 2),
        "audio": any(s.get("codec_type") == "audio" for s in d["streams"]),
        "device": tags.get("com.apple.quicktime.model"),
        "lat": lat, "lon": lon,
    }


def grab(f: Path, t: float, h: int) -> Image.Image:
    """Кадр в момент t, высота h (поворот iPhone ffmpeg учитывает сам)."""
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(f), "-frames:v", "1",
                          "-vf", f"scale=-2:{h}", "-f", "image2pipe", "-vcodec", "mjpeg", "-"],
                         capture_output=True, check=False).stdout
    if not out:
        return Image.new("RGB", (h * 9 // 16, h), "black")
    from io import BytesIO
    return Image.open(BytesIO(out)).convert("RGB")


def fit(img: Image.Image, w: int, h: int) -> Image.Image:
    img = img.copy()
    img.thumbnail((w, h))
    cell = Image.new("RGB", (w, h), (24, 24, 24))
    cell.paste(img, ((w - img.width) // 2, (h - img.height) // 2))
    return cell


def font(size: int):
    for p in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial Unicode.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--gap", type=float, default=30, help="пауза в съёмке (мин), после которой начинается новый выход")
    ap.add_argument("--cols", type=int, default=6)
    a = ap.parse_args()

    src = Path(a.src).expanduser()
    if not src.is_absolute() and not src.exists():
        src = EXCHANGE / a.src
    out = Path(a.out)
    (out / "frames").mkdir(parents=True, exist_ok=True)
    allfiles = sorted(p for p in src.iterdir() if p.suffix.lower() in VIDEO_EXT)
    cloud = [p.name for p in allfiles if in_cloud(p)]
    files = [p for p in allfiles if p.name not in cloud]
    if cloud:
        print(f"только в облаке (пропущены, чтение зависло бы): {len(cloud)}")

    # дубли « 2»
    dups, clips = [], []
    names = {p.name for p in allfiles}
    for p in files:
        m = DUP.match(p.name)
        if not m:
            clips.append(p)
            continue
        orig = m["stem"] + m["ext"]
        if orig in cloud:
            status = "ORIGINAL_IN_CLOUD"
        elif orig not in names:
            status = "NO_ORIGINAL"
        else:
            status = "SAME" if filecmp.cmp(src / orig, p, shallow=False) else "DIFF"
        dups.append({"file": p.name, "original": orig, "status": status})
        if status != "SAME":
            clips.append(p)
    print(f"файлов {len(files)}: клипов {len(clips)}, точных копий « 2» {sum(d['status'] == 'SAME' for d in dups)}")

    with ThreadPoolExecutor(6) as ex:
        info = list(ex.map(probe, clips))
    # время всех клипов — в часовом поясе съёмки iPhone (у скачанных MP4 дата бывает только в UTC)
    offsets = [datetime.fromisoformat(r["shot"]).utcoffset() for r in info if r["device"]]
    tz = timezone(max(set(offsets), key=offsets.count)) if offsets else timezone.utc
    for r in info:
        r["shot"] = datetime.fromisoformat(r["shot"]).astimezone(tz).isoformat()
    info.sort(key=lambda r: datetime.fromisoformat(r["shot"]))

    # выходы по паузам
    group, last = 0, None
    for r in info:
        t = datetime.fromisoformat(r["shot"])
        if last is None or t - last > timedelta(minutes=a.gap):
            group += 1
        r["group"] = group
        last = t + timedelta(seconds=r["duration"])
    for i, r in enumerate(info, 1):
        r["n"] = i

    # кадры: середина для листа, 5 кадров для полоски
    def frames(r):
        f = src / r["file"]
        d = max(r["duration"], 0.1)
        mid = grab(f, d * 0.5, CELL_H)
        strip = [grab(f, d * k, STRIP_H) for k in (0.1, 0.3, 0.5, 0.7, 0.9)]
        sw = sum(s.width for s in strip) + 4 * 4
        im = Image.new("RGB", (sw, STRIP_H), "black")
        x = 0
        for s in strip:
            im.paste(s, (x, 0))
            x += s.width + 4
        im.save(out / "frames" / f"{Path(r['file']).stem}.jpg", quality=80)
        return mid

    with ThreadPoolExecutor(6) as ex:
        mids = list(ex.map(frames, info))

    f_lab = font(17)
    for g in range(1, group + 1):
        idx = [i for i, r in enumerate(info) if r["group"] == g]
        rows = (len(idx) + a.cols - 1) // a.cols
        sheet = Image.new("RGB", (a.cols * CELL_W, rows * (CELL_H + LABEL_H)), (12, 12, 12))
        dr = ImageDraw.Draw(sheet)
        for k, i in enumerate(idx):
            r = info[i]
            x, y = (k % a.cols) * CELL_W, (k // a.cols) * (CELL_H + LABEL_H)
            sheet.paste(fit(mids[i], CELL_W, CELL_H), (x, y))
            hm = datetime.fromisoformat(r["shot"]).strftime("%H:%M")
            dr.text((x + 6, y + CELL_H + 7), f"#{r['n']} · {hm} · {r['duration']:.0f}с", fill="white", font=f_lab)
        sheet.save(out / f"sheet-{g:02d}.jpg", quality=82)

    (out / "footage.json").write_text(json.dumps({"src": str(src), "gap_min": a.gap, "clips": info, "duplicates": dups},
                                                 ensure_ascii=False, indent=1))

    # FOOTAGE.md
    L = [f"# Разбор исходников: `{src.name}`", "",
         f"Создано `tools/footage.py` {datetime.now():%Y-%m-%d %H:%M}. Клипов {len(info)}, "
         f"общая длительность {sum(r['duration'] for r in info) / 60:.1f} мин, выходов {group} (пауза > {a.gap:g} мин).",
         f"GPS есть у {sum(r['lat'] is not None for r in info)} клипов.",
         f"**Не разобраны, только в iCloud: {len(cloud)} файлов** — перезапустить разбор, когда скачаются." if cloud else "",
         "", "## Выходы", "",
         "| Выход | Когда (местное) | Клипов | Минут | Лист | Место (заполняет пользователь) |", "|---|---|---|---|---|---|"]
    for g in range(1, group + 1):
        rs = [r for r in info if r["group"] == g]
        t0, t1 = datetime.fromisoformat(rs[0]["shot"]), datetime.fromisoformat(rs[-1]["shot"])
        L.append(f"| {g} | {t0:%d.%m %H:%M}–{t1:%H:%M} | {len(rs)} (#{rs[0]['n']}–{rs[-1]['n']}) | "
                 f"{sum(r['duration'] for r in rs) / 60:.1f} | [sheet-{g:02d}.jpg](sheet-{g:02d}.jpg) | |")
    L += ["", "## Клипы", "", "| # | Файл | Время | Сек | Выход | Устройство | GPS |", "|---|---|---|---|---|---|---|"]
    for r in info:
        gps = f"{r['lat']:.4f}, {r['lon']:.4f}" if r["lat"] is not None else ""
        L.append(f"| {r['n']} | {r['file']} | {datetime.fromisoformat(r['shot']):%d.%m %H:%M} | {r['duration']:.0f} | "
                 f"{r['group']} | {r['device'] or '—'} | {gps} |")
    if dups:
        L += ["", "## Дубли « 2»", "", "SAME — точная копия (можно удалить только после «да» пользователя); "
              "DIFF/NO_ORIGINAL — не трогать, разобраны как отдельные клипы.", "",
              "| Файл | Оригинал | Итог |", "|---|---|---|"]
        L += [f"| {d['file']} | {d['original']} | {d['status']} |" for d in dups]
    (out / "FOOTAGE.md").write_text("\n".join(L) + "\n")
    print(f"готово: {out}/FOOTAGE.md, листов {group}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
