"""Похожесть роликов по отпечатку картинки (PDQ от Meta, приём vPDQ): насколько Instagram может узнать повтор. Исследование research/2026-11-17-уникализация-замер.md.

Запуск: engine/remotion/.venv/bin/python tools/similarity.py <оригинал.mp4> <вариант.mp4> [ещё варианты…]
Кадр раз в секунду → PDQ-хэш (256 бит); кадр «совпал», если в другом ролике есть кадр на расстоянии ≤ 31 (порог из README vPDQ).
Итог: % совпавших кадров варианта с оригиналом; ≥ 80 % — по README vPDQ это «то же видео».
"""
import subprocess, sys
import numpy as np, pdqhash

W = 256
FPS = 10  # плотная выборка: при 1 к/с сдвиг на 0,5 с давал ложные 29 %


def hashes(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{W}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, W, W, 3)
    return np.array([pdqhash.compute(f)[0].astype(bool) for f in frames])


def match(a: np.ndarray, b: np.ndarray, thr: int = 31) -> float:
    d = (a[:, None, :] != b[None, :, :]).sum(-1)
    return float((d.min(1) <= thr).mean() * 100)


if __name__ == "__main__":
    o = hashes(sys.argv[1])
    for p in sys.argv[2:]:
        v = hashes(p)
        print(f"{match(v, o):5.1f} %  {p}")
