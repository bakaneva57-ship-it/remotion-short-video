"""Похожесть роликов по отпечатку картинки (PDQ от Meta, приём vPDQ): насколько Instagram может узнать повтор. Исследование research/2026-11-17-уникализация-замер.md.

Запуск: engine/remotion/.venv/bin/python tools/similarity.py <оригинал.mp4> <вариант.mp4> [ещё варианты…]
Кадр раз в секунду → PDQ-хэш (256 бит); кадр «совпал», если в другом ролике есть кадр на расстоянии ≤ 31 (порог из README vPDQ).
Звук: Chromaprint (fpcalc), окна ~5 с, совпало при ≤35 % разных бит.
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


def audio(path: str) -> np.ndarray:
    """Звуковой отпечаток Chromaprint (fpcalc), ~8 значений в секунду."""
    out = subprocess.run(["fpcalc", "-raw", "-length", "600", path], capture_output=True, text=True, check=True).stdout
    line = next(l for l in out.splitlines() if l.startswith("FINGERPRINT="))
    return np.array([int(x) for x in line.split("=", 1)[1].split(",")], dtype=np.uint32)


def audio_match(a: np.ndarray, b: np.ndarray, win: int = 40, thr: float = 0.35) -> float:
    """% окон по ~5 с из варианта a, которые нашлись в оригинале b (доля несовпавших бит ≤ thr)."""
    bits = lambda x: np.unpackbits(x.view(np.uint8)).reshape(len(x), 32)
    A, B = bits(a), bits(b)
    hits, n = 0, 0
    for i in range(0, len(A) - win, win // 2):
        w = A[i:i + win]
        best = min((w != B[j:j + win]).mean() for j in range(0, len(B) - win))
        hits += best <= thr; n += 1
    return 100 * hits / max(n, 1)


if __name__ == "__main__":
    o, oa = hashes(sys.argv[1]), audio(sys.argv[1])
    print("картинка  звук   файл")
    for p in sys.argv[2:]:
        print(f"{match(hashes(p), o):5.1f} %  {audio_match(audio(p), oa):5.1f} %  {p}")
