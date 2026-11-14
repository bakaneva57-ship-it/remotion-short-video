"""Читалка ролика: лента событий по времени (подписи, текст в кадре, лица, удары звука, склейки) и цифры стиля.

Архитектура: knowledge/architecture/reader-v0.1.md. Всё локально и бесплатно: кадры — ffmpeg, текст и лица — Apple Vision
(vision.js через osascript), удары — энергия звука на numpy/scipy.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import numpy as np
from scipy.signal import find_peaks

from .util import LONG_VIDEO_S

FPS = 4               # кадров в секунду для чтения: печать по словам видна (≈0,5 с чтения на кадр)
FPS_LONG = 2          # для роликов длиннее LONG_S — вдвое быстрее, плашки всё равно видны
LONG_S = 90
FPS_YT = 1            # длинное видео (длиннее util.LONG_VIDEO_S, вкладка YouTube): 30 мин = 1 800 кадров, JPG вместо PNG (диск)
WATERMARK = 0.35      # строка (с поправкой на ошибки распознавания) в ≥35 % кадров — значок/ник, не подпись
CAPTION_H = 0.028     # высота строки ≥ 2,8 % кадра — подпись (у рефов 4–6 %); пункты в окнах-интерфейсах 1–2,5 % (5.11: 2,2 % путало их)
GAP = 2               # сколько кадров строка может «пропасть» (ошибка распознавания) и остаться той же


class ReadError(RuntimeError):
    pass


def duration_of(video: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError as e:
        raise ReadError(f"ffprobe не прочитал {video.name}") from e


def frames(video: Path, out: Path, fps: int, ext: str = "png") -> list[Path]:
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"fps={fps},scale=720:-2",
                        *(["-q:v", "3"] if ext == "jpg" else []), str(out / f"%05d.{ext}")], capture_output=True, text=True)
    if r.returncode:
        raise ReadError(f"ffmpeg: {r.stderr[-300:]}")
    return sorted(out.glob(f"*.{ext}"))


def vision(frames_dir: Path, n: int = 0) -> list[dict[str, Any]]:
    r = subprocess.run(["osascript", "-l", "JavaScript", str(Path(__file__).with_name("vision.js")), str(frames_dir)],
                       capture_output=True, text=True, timeout=max(1800, n * 2))
    if r.returncode:
        raise ReadError(f"Apple Vision: {r.stderr[-300:]}")
    return json.loads(r.stdout)


def beats(video: Path, sr: int = 22050) -> list[float]:
    """Удары звука: резкие подъёмы громкости (огибающая энергии в окнах 23 мс, пики выше среднего на 1,5 разброса)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    pcm = np.frombuffer(r.stdout, dtype=np.float32)
    if r.returncode or pcm.size < sr:
        return []  # без звука — ударов нет
    hop = 512
    n = pcm.size // hop
    energy = np.log1p(100 * np.sqrt((pcm[: n * hop].reshape(n, hop) ** 2).mean(axis=1)))
    rise = np.maximum(np.diff(energy, prepend=energy[0]), 0)
    peaks, _ = find_peaks(rise, height=rise.mean() + 2.5 * rise.std(), distance=int(0.25 * sr / hop))  # слоги речи — ниже порога
    return [round(float(p * hop / sr), 2) for p in peaks]


def _similar(a: str, b: str) -> bool:
    a, b = a.lower(), b.lower()
    return a.startswith(b) or b.startswith(a) or SequenceMatcher(None, a, b).ratio() >= 0.7


def _key(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum())


def _watermarks(rows: list[dict[str, Any]]) -> set[str]:
    """Значок/ник автора: строка, которая (с ошибками распознавания: GPRONIN/SPRONIN) есть в большой доле кадров."""
    groups: list[dict] = []  # {key, frames:set, strings:set}
    for i, r in enumerate(rows):
        for s in {t["s"] for t in r["text"]}:
            k = _key(s)
            if len(k) < 3:
                continue
            g = next((g for g in groups if SequenceMatcher(None, g["key"], k).ratio() >= 0.75), None)
            if not g:
                g = {"key": k, "frames": set(), "strings": set()}
                groups.append(g)
            g["frames"].add(i)
            g["strings"].add(s)
    return {s for g in groups if len(g["frames"]) >= WATERMARK * len(rows) for s in g["strings"]}


def _track(rows: list[dict[str, Any]], key: str, same) -> list[dict[str, Any]]:
    """Склеить появления по кадрам в «жизни»: объект от кадра from до кадра to (с пропуском до GAP кадров)."""
    done: list[dict] = []
    live: list[dict] = []
    for i, r in enumerate(rows):
        for item in r[key]:
            hit = next((t for t in live if same(t, item)), None)
            if hit:
                hit["to"] = i
                hit["seen"].append(item)
            else:
                live.append({"from": i, "to": i, "seen": [item]})
        still = [t for t in live if i - t["to"] <= GAP]
        done += [t for t in live if i - t["to"] > GAP]
        live = still
    return done + live


def read(video: Path, cuts: list[float] | None = None, *, fps: int | None = None) -> dict[str, Any]:
    dur = duration_of(video)
    fps = fps or (FPS if dur <= LONG_S else FPS_LONG if dur <= LONG_VIDEO_S else FPS_YT)
    tmp = Path(tempfile.mkdtemp(prefix="reading-"))
    try:
        shots = frames(video, tmp, fps, "png" if dur <= LONG_VIDEO_S else "jpg")
        rows = vision(tmp, len(shots)) if shots else []
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not rows:
        raise ReadError("нет кадров")
    total = len(rows)
    mark = _watermarks(rows)
    for r in rows:
        r["text"] = [t for t in r["text"] if t["s"] not in mark and len(t["s"].strip()) > 1]

    def same_text(t: dict, item: dict) -> bool:
        last = t["seen"][-1]
        return abs(last["y"] - item["y"]) < 0.035 and _similar(last["s"], item["s"])

    def same_face(t: dict, item: dict) -> bool:
        last = t["seen"][-1]
        return abs(last["x"] - item["x"]) < 0.15 and abs(last["y"] - item["y"]) < 0.15

    sec = lambda i: round(i / fps, 2)  # noqa: E731
    text = []
    for t in _track(rows, "text", same_text):
        seen = t["seen"]
        final = max(seen, key=lambda s: (len(s["s"]), s["c"]))  # самая полная версия строки
        h = float(np.median([s["h"] for s in seen]))
        kind = "caption" if h >= CAPTION_H and len(seen) >= 2 else "ui"
        grew = len(seen) > 1 and len(seen[0]["s"]) < len(final["s"]) and final["s"].lower().startswith(seen[0]["s"].lower()[:3])
        text.append({"from": sec(t["from"]), "to": sec(t["to"] + 1), "s": final["s"], "kind": kind, "typing": grew,
                     "box": [final["x"], final["y"], final["w"], round(h, 3)]})
    text.sort(key=lambda t: (t["from"], t["box"][1]))
    faces = [{"from": sec(t["from"]), "to": sec(t["to"] + 1),
              "box": [round(float(np.median([s[k] for s in t["seen"]])), 3) for k in ("x", "y", "w", "h")]}
             for t in _track(rows, "faces", same_face) if len(t["seen"]) >= 2]  # один кадр — случайность
    hits = beats(video)
    duration = round(total / fps, 2)
    return {"fps": fps, "duration": duration, "watermark": sorted(mark), "text": text, "faces": faces, "beats": hits,
            "numbers": numbers(text, faces, hits, cuts or [], duration)}


def numbers(text: list[dict], faces: list[dict], hits: list[float], cuts: list[float], duration: float) -> dict[str, Any]:
    """Цифры стиля из ленты: по ним описываем стиль и сверяем черновик с рефом."""
    caps = [t for t in text if t["kind"] == "caption"]
    zone = lambda y: "верх" if y < 0.33 else ("середина" if y < 0.66 else "низ")  # noqa: E731
    zones = [zone(t["box"][1] + t["box"][3] / 2) for t in caps]
    face_time = sum(f["to"] - f["from"] for f in faces)
    on_beat = sum(1 for c in cuts if any(abs(c - b) <= 0.1 for b in hits))
    return {
        "captions": len(caps),
        "captions_per_10s": round(10 * len(caps) / duration, 1) if duration else 0,
        "caption_words_avg": round(float(np.mean([len(t["s"].split()) for t in caps])), 1) if caps else 0,
        "caption_hold_avg_s": round(float(np.mean([t["to"] - t["from"] for t in caps])), 2) if caps else 0,
        "caption_zone": max(set(zones), key=zones.count) if zones else None,
        "caption_zones": {z: zones.count(z) for z in ("верх", "середина", "низ") if zones.count(z)},
        "typing_share": round(sum(t["typing"] for t in caps) / len(caps), 2) if caps else 0,
        "ui_text_lines": sum(1 for t in text if t["kind"] == "ui"),
        "face_share": round(min(face_time / duration, 1), 2) if duration else 0,
        "beats": len(hits),
        "cuts_on_beat_share": round(on_beat / len(cuts), 2) if cuts else None,
    }
