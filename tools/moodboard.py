"""Мудборд ролика-референса: склейки, кадр каждого плана, ритм, палитра, громкость, доля кадров с лицом.

Запуск (нужны numpy, Pillow, opencv из venv движка):
  engine/remotion/.venv/bin/python tools/moodboard.py <видео> <папка_мудборда> [--mode events|scene] [--cols 6] [--fps 15] [--max-frames N]
  обычно папка: projects/<проект>/moodboard/<имя_рефа>/
Результат в папке:
  sheet.jpg        лист кадров (по кадру из середины каждого плана, подпись: номер и время)
  palette.png      5 основных цветов ролика
  moodboard.json   цифры: размер, fps, длительность, склейки, длины планов, палитра, громкость, лица
  MOODBOARD.md     человекочитаемое описание + место для разбора приёмов (заполняет Claude, глядя на sheet.jpg)
  frames/          кадры планов (в git не идут)
Планы режутся по событиям: --mode events (по умолчанию) ловит склейки, джамп-каты и появление вставок;
--mode scene только смены сцены фильтром ffmpeg (порог --scene: меньше = больше склеек).
Длинное видео (> LONG_S, вкладка YouTube, architecture/youtube-tab-v0.1.md) режим выбирает сам: события 8 к/с и не больше
48 кадров на лист и в Базу (равномерно по планам; склейки считаются все; доля лица и палитра — по этим планам).
--fps/--max-frames задают это вручную.
Точность events (--sens 3) проверена 2026-11-03 на «Делегируй» против его плана: найдено 76% появлений/уходов
окон-вставок (±0,3 с), 72% найденного совпадает с окнами; остальное в основном смены плашек и джамп-каты.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def probe(video: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
         "-of", "json", str(video)], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    st = d["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    return {"width": st["width"], "height": st["height"], "fps": round(int(num) / int(den), 2), "duration": float(d["format"]["duration"])}


def scene_cuts(video: Path, threshold: float) -> list[float]:
    err = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(video), "-vf", f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", err)]


def visual_events(video: Path, sens: float = 3.0, fps: int = 15, min_gap: float = 0.3) -> list[float]:
    """Резкие изменения картинки (склейки, джамп-каты, появление/уход вставок): всплески разницы соседних кадров.
    Порог адаптивный: медиана + sens·MAD (меньше sens = больше событий), чтобы речь и движение рук не считались событиями."""
    w, h = 72, 128
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={w}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w)
    diff = np.empty(max(len(frames) - 1, 0), np.float32)  # по кускам: 30 мин целиком во float32 — ≈ 1 ГБ на 8 ГБ Mac
    for i in range(0, len(diff), 2000):
        part = frames[i:i + 2001].astype(np.int16)
        diff[i:i + len(part) - 1] = np.abs(np.diff(part, axis=0)).mean(axis=(1, 2))
    med = float(np.median(diff))
    mad = float(np.median(np.abs(diff - med))) or 1.0
    peaks, last = [], -1.0
    for i, d in enumerate(diff):
        t = (i + 1) / fps
        if d > med + sens * mad and d >= diff[max(0, i - 1)] and d >= diff[min(len(diff) - 1, i + 1)] and t - last >= min_gap:
            peaks.append(round(t, 2))
            last = t
    return peaks


def loudness(video: Path) -> float | None:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else None


def grab(video: Path, t: float, dst: Path) -> None:
    """Кадр на секунде t; если t позже конца картинки (видео бывает короче звука) — последний кадр видео."""
    for seek in (["-ss", f"{t:.2f}"], ["-sseof", "-0.2"]):
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", *seek, "-i", str(video), "-frames:v", "1", "-vf", "scale=360:-2", str(dst)],
                           capture_output=True)
        if r.returncode == 0 and dst.exists() and dst.stat().st_size:
            return
    raise subprocess.CalledProcessError(r.returncode, r.args, r.stdout, r.stderr)


def palette(images: list[Path], k: int = 5) -> list[str]:
    px = np.concatenate([np.asarray(Image.open(p).convert("RGB").resize((64, 64))).reshape(-1, 3) for p in images]).astype(np.float32)
    _, labels, centers = cv2.kmeans(px, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3, cv2.KMEANS_PP_CENTERS)
    order = np.argsort(-np.bincount(labels.flatten(), minlength=k))
    return ["#%02x%02x%02x" % tuple(int(c) for c in centers[i]) for i in order]


LONG_S = 180  # = engine/factory/util.py LONG_VIDEO_S (скрипт запускается отдельно, без пакета factory)
YUNET = Path(__file__).resolve().parent.parent / "engine/remotion/models/yunet.onnx"  # тот же детектор, что в detect_faces.py


def has_face(img: Path, detector) -> bool:
    im = cv2.imread(str(img))
    detector.setInputSize((im.shape[1], im.shape[0]))
    _, found = detector.detect(im)
    return found is not None and len(found) > 0


def font(size: int):
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def contact_sheet(frames: list[tuple[Path, float, int]], cols: int, dst: Path) -> None:
    w, h = Image.open(frames[0][0]).size
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (h + 28)), "white")
    d, f = ImageDraw.Draw(sheet), font(20)
    for i, (p, t, n) in enumerate(frames):
        x, y = (i % cols) * w, (i // cols) * (h + 28)
        sheet.paste(Image.open(p), (x, y + 28))
        m, s = divmod(t, 60)
        d.text((x + 6, y + 4), f"#{n}  {int(m)}:{s:04.1f}", fill="black", font=f)
    sheet.save(dst, quality=85)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--mode", choices=["events", "scene"], default="events",
                    help="events: всплески разницы кадров (ловит вставки и джамп-каты, для разговорных); scene: только смены сцены")
    ap.add_argument("--scene", type=float, default=0.3)
    ap.add_argument("--sens", type=float, default=3.0, help="чувствительность events: 3 мелкие вставки, 6 только крупные события")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--fps", type=int, help="кадров в секунду для поиска событий (по умолчанию 15, длинное видео — 8)")
    ap.add_argument("--max-frames", type=int, help="не больше N кадров планов на лист и в Базу (0 — все; длинное видео — 48)")
    a = ap.parse_args()
    video, out = Path(a.video).expanduser(), Path(a.out).expanduser()
    (out / "frames").mkdir(parents=True, exist_ok=True)

    info = probe(video)
    long = info["duration"] > LONG_S
    a.fps = a.fps or (8 if long else 15)
    a.max_frames = (48 if long else 0) if a.max_frames is None else a.max_frames
    found = scene_cuts(video, a.scene) if a.mode == "scene" else visual_events(video, a.sens, a.fps)
    bounds = [0.0] + [t for t in found if 0.05 < t < info["duration"] - 0.05] + [info["duration"]]
    shots = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]
    picked = range(len(shots))
    if 0 < a.max_frames < len(shots):
        picked = sorted({round(x) for x in np.linspace(0, len(shots) - 1, a.max_frames)})
    frames = []
    for i in picked:
        s, e = shots[i]
        p = out / "frames" / f"shot{i + 1:03d}.jpg"
        grab(video, (s + e) / 2, p)
        frames.append((p, s, i + 1))
    detector = cv2.FaceDetectorYN.create(str(YUNET), "", (360, 640), 0.6, 0.3, 5000)
    faces = [has_face(p, detector) for p, _, _ in frames]
    lens = [round(e - s, 2) for s, e in shots]
    seen = [lens[i] for i in picked]  # доля лица — по планам с кадром (при --max-frames это выборка)
    face_time = sum(l for l, f in zip(seen, faces) if f) / (sum(seen) or 1) * info["duration"]
    colors = palette([p for p, _, _ in frames])

    contact_sheet(frames, a.cols, out / "sheet.jpg")
    pal = Image.new("RGB", (500, 100))
    for i, c in enumerate(colors):
        ImageDraw.Draw(pal).rectangle([i * 100, 0, i * 100 + 100, 100], fill=c)
    pal.save(out / "palette.png")

    data = {
        "source": str(video), **info,
        "shots": len(shots), "cuts": bounds[1:-1], "shot_lengths": lens,
        "avg_shot": round(float(np.mean(lens)), 2), "median_shot": round(float(np.median(lens)), 2),
        "shortest": min(lens), "longest": max(lens),
        "palette": colors, "loudness_lufs": loudness(video),
        "face_share": round(face_time / info["duration"], 2), "mode": a.mode, "scene_threshold": a.scene,
        "frames_on_sheet": len(frames), "events_fps": a.fps,
    }
    (out / "moodboard.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    md = out / "MOODBOARD.md"
    analysis = ""
    if md.exists():
        m = re.search(r"## Разбор приёмов\n(.*)", md.read_text(), re.S)
        analysis = m.group(1) if m else ""
    md.write_text(f"""# Мудборд: {video.name}

> Сгенерировано `tools/moodboard.py` (режим {a.mode}{', порог ' + str(a.scene) if a.mode == 'scene' else ''}). Цифры: `moodboard.json`; кадры: `sheet.jpg`; палитра: `palette.png`.
> Раздел «Разбор приёмов» заполняется вручную и при перезапуске сохраняется.

| Параметр | Значение |
|---|---|
| Размер, fps | {info['width']}×{info['height']}, {info['fps']} к/с |
| Длительность | {info['duration']:.1f} с |
| Планов | {len(shots)} (средний {data['avg_shot']} с, медиана {data['median_shot']} с, от {data['shortest']} до {data['longest']} с) |
| Лицо в кадре | ≈ {data['face_share'] * 100:.0f}% времени |
| Громкость | {data['loudness_lufs']} LUFS |
| Палитра | {' '.join(f'`{c}`' for c in colors)} |

![sheet](sheet.jpg)

## Ритм (длина каждого плана, с)
{' · '.join(f'{l:g}' for l in lens)}

## Разбор приёмов
{analysis or '''- Хук (0–3 с):
- Подписи: шрифт, размер, место, анимация:
- Вставки: тип, размер, где относительно лица, сколько держатся:
- Переходы и движения камеры:
- Звук: музыка, эффекты, на что ставятся:
- Что взять себе / чего не брать:
'''}""")
    print(f"мудборд: {out} ({len(shots)} планов, средний {data['avg_shot']} с)")


if __name__ == "__main__":
    main()
