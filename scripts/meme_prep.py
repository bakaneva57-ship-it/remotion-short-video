"""Готовит скачанные клипы для ролика: срез водяных знаков, увеличение, 30 к/с, однокадровые превращает в 4-секундное видео.

Запуск:  python3 -I scripts/meme_prep.py <папка с NN_имя.mp4> public/memes
Результат: public/memes/NN_имя.mp4 и public/memes/meta.json (ширина, высота после кропа, длина). ВНИМАНИЕ: meta.json
перезаписывается данными только этой папки; ширину и высоту потом переносим в src/reel80/memes.ts.
Кроп по имени файла: CROP[имя] = (доля ширины, доля высоты, сдвиг по x, сдвиг по y), всё от левого верхнего угла.
"""

import json
import subprocess
import sys
from pathlib import Path

CROP = {
    "01_chill": (1, 0.8, 0, 0),
    "05_math": (0.94, 0.92, 0, 0),
    "06_cat_typing": (0.84, 0.88, 0, 0),
    "08_oldbook": (1, 0.95, 0, 0),
    "25_tiktok": (1, 0.93, 0, 0),
    "32_pain": (1, 0.88, 0, 0.12),
    "37_bible": (1, 0.94, 0, 0),
}


def probe(path: Path) -> tuple[int, int, float]:
    raw = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    data = json.loads(raw)
    return data["streams"][0]["width"], data["streams"][0]["height"], float(data["format"]["duration"])


def main(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    meta = {}
    for clip in sorted(src.glob("*.mp4")):
        w, h, d = probe(clip)
        cw, ch, cx, cy = CROP.get(clip.stem, (1, 1, 0, 0))
        cw_px, ch_px = int(w * cw) // 2 * 2, int(h * ch) // 2 * 2
        x_px, y_px = int(w * cx) // 2 * 2, int(h * cy) // 2 * 2
        vf = f"crop={cw_px}:{ch_px}:{x_px}:{y_px},scale={cw_px * 2}:{ch_px * 2}:flags=lanczos,unsharp=5:5:0.5,fps=30,format=yuv420p"
        out = dst / clip.name
        if d < 0.2:  # однокадровый клип: делаем 4 секунды из одной картинки
            png = dst / f"{clip.stem}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-frames:v", "1", str(png)], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", str(png), "-t", "4", "-vf", vf, str(out)], check=True)
            png.unlink()
            length = 4.0
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", vf, "-an", str(out)], check=True)
            length = d
        meta[clip.stem] = {"w": cw_px, "h": ch_px, "dur": round(length, 2), "static": d < 0.2}
        print(clip.stem, meta[clip.stem])
    (dst / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
