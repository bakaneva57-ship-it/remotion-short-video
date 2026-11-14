"""Глубокий разбор рефа по слоям (читалка v0.2): как появляется и уходит каждая подпись (размытие, рост, сдвиг, сколько кадров),
цвет и размер текста, как подписи стоят относительно окон-плашек, есть ли музыка и какой темп.

Работает поверх reading.json (читалка v0.1). Всё локально: ffmpeg + numpy. Архитектура: knowledge/architecture/reader-v0.1.md, раздел v0.2.
"""
from __future__ import annotations

import subprocess
import json
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

W, H = 360, 640          # кадр для замеров (вертикаль 9:16)
LUM_TEXT = 222           # яркость белого текста (свитер/стена ниже)
MAX_CAPTIONS = 60        # глубокий разбор — не больше стольких подписей (по времени равномерно)


def _fps(video: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "json",
                        str(video)], capture_output=True, text=True)
    # CSV добавляет запятую при side_data у H.264; JSON отделяет частоту от побочных данных.
    return float(Fraction(json.loads(r.stdout)["streams"][0]["r_frame_rate"]))


def _clip(video: Path, t0: float, dur: float, box: tuple[int, int, int, int]) -> np.ndarray:
    """Кадры участка ролика в родной частоте, вырезанные по рамке (x, y, w, h в пикселях кадра W×H): массив [кадр, y, x, rgb]."""
    x, y, w, h = box
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t0, 0):.3f}", "-t", f"{dur:.3f}", "-i", str(video),
                        "-vf", f"scale={W}:{H},crop={w}:{h}:{x}:{y}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.uint8)
    n = a.size // (w * h * 3)
    return a[: n * w * h * 3].reshape(n, h, w, 3).astype(np.float32)


def _text_mask(f: np.ndarray) -> np.ndarray:
    """Пиксели текста: белые (яркие и бесцветные) или жёлтые/цветные-яркие (акцент)."""
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    white = (lum > LUM_TEXT) & (np.abs(r - b) < 40)
    accent = (r > 190) & (g > 170) & (b < 0.7 * r)  # жёлтый/лимонный
    return white | accent


def _sharp(gray: np.ndarray) -> float:
    lap = gray[1:-1, 1:-1] * 4 - gray[:-2, 1:-1] - gray[2:, 1:-1] - gray[1:-1, :-2] - gray[1:-1, 2:]
    return float(lap.var())


def _measure(frames: np.ndarray) -> list[dict[str, float]]:
    out = []
    for f in frames:
        m = _text_mask(f)
        ys, xs = np.nonzero(m)
        gray = f.mean(axis=2)
        out.append({"n": float(m.sum()), "sharp": _sharp(gray),
                    "cx": float(xs.mean()) if xs.size else np.nan, "cy": float(ys.mean()) if ys.size else np.nan,
                    "w": float(xs.max() - xs.min()) if xs.size > 20 else 0.0})
    return out


def _motion(m: list[dict[str, float]], fps: float, appear: bool, anchor: int) -> dict[str, Any]:
    """Тип появления (или ухода, если appear=False) по ряду замеров: мгновенно / из размытия / рост / сдвиг / проявление.
    anchor — номер кадра, где читалка впервые (или в последний раз) увидела подпись; распознавание не видит размытый текст,
    поэтому начало ищем раньше: последний «провал» (текста почти нет) перед кадром, где подпись встала на место."""
    seq = m if appear else m[::-1]
    a = anchor if appear else len(m) - 1 - anchor
    full = max(seq[a:] or seq, key=lambda s: s["n"])
    if full["n"] < 30:
        return {"type": "не видно"}
    lo = max(0, a - int(0.3 * fps))
    settle = next((i for i in range(lo, len(seq)) if seq[i]["n"] >= 0.9 * full["n"] and seq[i]["sharp"] >= 0.8 * full["sharp"]), a)
    dip = next((i for i in range(settle, -1, -1) if seq[i]["n"] < 0.15 * full["n"]), None)
    if dip is None:
        return {"type": "смена на месте (без провала)", "frames": 0, "seconds": 0.0}
    start = dip + 1
    s0 = seq[min(start, settle)]
    frames_n = settle - start
    kinds = []
    if frames_n <= 1:
        kinds.append("мгновенно")
    else:
        if s0["sharp"] < 0.5 * full["sharp"]:
            kinds.append("из размытия")
        if full["w"] and s0["w"] < 0.85 * full["w"]:
            kinds.append("рост")
        dx, dy = full["cx"] - s0["cx"], full["cy"] - s0["cy"]
        if not np.isnan(dx) and max(abs(dx), abs(dy)) > 6:
            way = ("снизу" if dy < 0 else "сверху") if abs(dy) >= abs(dx) else ("справа" if dx < 0 else "слева")
            kinds.append(f"сдвиг {way}" if appear else f"уход {'вниз' if dy > 0 else 'вверх'}")
        if not kinds:
            kinds.append("проявление")
    return {"type": " + ".join(kinds), "frames": int(frames_n), "seconds": round(frames_n / fps, 2)}


def _color(f: np.ndarray) -> str | None:
    m = _text_mask(f)
    if m.sum() < 30:
        return None
    r, g, b = (int(np.median(f[..., i][m])) for i in range(3))
    return f"#{r:02X}{g:02X}{b:02X}"


def captions(video: Path, reading: dict[str, Any]) -> list[dict[str, Any]]:
    """Появление/уход, цвет и размер каждой подписи (до MAX_CAPTIONS, равномерно по ролику)."""
    fps = _fps(video)
    caps = [t for t in reading["text"] if t["kind"] == "caption"]
    if len(caps) > MAX_CAPTIONS:
        step = len(caps) / MAX_CAPTIONS
        caps = [caps[int(i * step)] for i in range(MAX_CAPTIONS)]
    out = []
    for c in caps:
        x, y, w, h = c["box"]
        px = (int(max(0, (x - 0.12) * W)), int(max(0, (y - 0.03) * H)))
        size = (min(W - px[0], int((w + 0.24) * W)), min(H - px[1], int((h + 0.06) * H)))
        if size[0] < 8 or size[1] < 8:
            continue
        box = (*px, *size)
        inn = _measure(_clip(video, c["from"] - 0.8, 1.4, box))     # подпись видна читалкой с кадра 0,8 с от начала окна
        outm = _measure(_clip(video, c["to"] - 0.6, 1.2, box))      # в последний раз видна на 0,6 с
        mid = _clip(video, (c["from"] + c["to"]) / 2, 0.05, box)
        out.append({"from": c["from"], "to": c["to"], "s": c["s"], "words": len(c["s"].split()),
                    "height_px_1920": round(h * 1920), "y": round(y + h / 2, 3), "x": round(x + w / 2, 3),
                    "color": _color(mid[0]) if len(mid) else None,
                    "in": _motion(inn, fps, True, int(0.8 * fps)), "out": _motion(outm, fps, False, int(0.6 * fps))})
    return out


def windows(reading: dict[str, Any]) -> list[dict[str, Any]]:
    """Окна-плашки (скрины интерфейсов): мелкий текст кучей → рамка по времени; где при этом стоит подпись."""
    # окно — кучка МЕЛКИХ строк рядом; крупное (недопроявленная подпись, вывеска в кадре) в окно не входит (5.11)
    ui = [t for t in reading["text"] if t["kind"] == "ui" and t["box"][3] < 0.03]
    spans: list[dict[str, Any]] = []
    for t in sorted(ui, key=lambda t: t["from"]):
        x, y, w, h = t["box"]
        s = next((s for s in spans if t["from"] <= s["to"] + 0.25 and s["y0"] - 0.06 <= y <= s["y1"] + 0.06
                  and x < s["x1"] + 0.1 and x + w > s["x0"] - 0.1), None)
        if s:
            s["to"] = max(s["to"], t["to"])
            s["x0"], s["y0"] = min(s["x0"], x), min(s["y0"], y)
            s["x1"], s["y1"] = max(s["x1"], x + w), max(s["y1"], y + h)
            s["lines"] += 1
        else:
            spans.append({"from": t["from"], "to": t["to"], "x0": x, "y0": y, "x1": x + w, "y1": y + h, "cy": y + h / 2, "lines": 1})
    caps = [t for t in reading["text"] if t["kind"] == "caption"]
    out = []
    for s in spans:
        if s["lines"] < 3 or s["to"] - s["from"] < 0.5:
            continue  # одна-две строки мелкого текста — не окно
        during = [c for c in caps if c["from"] < s["to"] and c["to"] > s["from"]]
        rel = [("над окном" if c["box"][1] + c["box"][3] <= s["y0"] else "под окном" if c["box"][1] >= s["y1"] else "на окне")
               for c in during]
        out.append({"from": s["from"], "to": s["to"], "box": [round(s["x0"], 3), round(s["y0"], 3), round(s["x1"] - s["x0"], 3),
                                                              round(s["y1"] - s["y0"], 3)],
                    "zone": "верх" if s["cy"] < 0.4 else "низ" if s["cy"] > 0.6 else "середина", "lines": s["lines"],
                    "captions_relative": {k: rel.count(k) for k in set(rel)}})
    return out


def music(video: Path, sr: int = 16000) -> dict[str, Any]:
    """Есть ли музыка под голосом: громкость фона в паузах речи относительно голоса + тональность + ровный темп ударов."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    pcm = np.frombuffer(r.stdout, dtype=np.float32)
    if pcm.size < sr * 2:
        return {"verdict": "нет звука"}
    hop = int(0.05 * sr)
    n = pcm.size // hop
    fr = pcm[: n * hop].reshape(n, hop)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-9)
    speech, floor = np.percentile(db, 90), np.percentile(db, 12)
    quiet = fr[db <= np.percentile(db, 20)]
    spec = np.abs(np.fft.rfft(quiet * np.hanning(hop), axis=1)) + 1e-9
    flat = float(np.mean(np.exp(np.log(spec).mean(axis=1)) / spec.mean(axis=1)))  # 1 — шум, ближе к 0 — тон (музыка)
    env = np.maximum(np.diff(db, prepend=db[0]), 0)
    env = env - env.mean()
    ac = np.correlate(env, env, "full")[env.size - 1:]
    lags = np.arange(ac.size) * 0.05
    band = (lags >= 60 / 180) & (lags <= 60 / 70)
    k = int(np.argmax(np.where(band, ac, -np.inf)))
    strength = float(ac[k] / (ac[0] + 1e-9))
    gap = float(speech - floor)
    has = gap < 30 and flat < 0.35
    return {"verdict": "музыка фоном" if has else "без музыки (или очень тихо)", "bed_below_voice_db": round(gap, 1),
            "tonal_in_pauses": round(flat, 2), "tempo_bpm": round(60 / lags[k]) if strength > 0.15 else None,
            "tempo_strength": round(strength, 2)}


def summary(caps: list[dict[str, Any]], wins: list[dict[str, Any]]) -> dict[str, Any]:
    """Итог по слоям словами-цифрами: как обычно появляется подпись, какого цвета акцент, где окна."""
    def most(xs: list[str]) -> str | None:
        return max(set(xs), key=xs.count) if xs else None
    ins = [c["in"]["type"] for c in caps if c["in"].get("type") not in (None, "не видно")]
    outs = [c["out"]["type"] for c in caps if c["out"].get("type") not in (None, "не видно")]
    colors = [c["color"] for c in caps if c["color"]]
    accents = [c for c in caps if c["color"] and int(c["color"][5:7], 16) < 0.7 * int(c["color"][1:3], 16)]
    return {"caption_in": most(ins), "caption_in_share": {k: ins.count(k) for k in set(ins)},
            "caption_in_seconds": round(float(np.median([c["in"]["seconds"] for c in caps if "seconds" in c["in"]])), 2) if caps else None,
            "caption_out": most(outs), "caption_height_px_1920": int(np.median([c["height_px_1920"] for c in caps])) if caps else None,
            "accent_share": round(len(accents) / len(caps), 2) if caps else 0,
            "accent_color": most([c["color"] for c in accents]) if accents else None,
            "main_color": most([c for c in colors if c not in {a["color"] for a in accents}]),
            "accent_height_px_1920": int(np.median([c["height_px_1920"] for c in accents])) if accents else None,
            "windows": len(wins), "window_zone": most([w["zone"] for w in wins]),
            "caption_vs_window": most([k for w in wins for k in w["captions_relative"]])}
