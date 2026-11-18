#!/usr/bin/env python3
"""Проверка и исправление «звук только в одном ухе»: мёртвый канал у стерео-дорожки (t-mono-audio, 18.11).

Различает: настоящее стерео, моно, одинаковые каналы (dual-mono), один мёртвый канал на всём файле (исправляется),
смешанный случай (блокирует, решает человек), тишину. Настоящее стерео не трогаем. Только ffmpeg + numpy.

  python3 engine/factory/audio_channels.py check <файл> [--json]     # код выхода 0 ок, 3 можно исправить, 4 блок, 5 тишина
  python3 engine/factory/audio_channels.py fix <вход> <выход>         # видео копируется, звук → AAC; после — перепроверка
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 16000
WIN_S = 0.1
ACTIVE_DB = -50.0      # окно «звучит», если громкий канал выше этого (dBFS RMS)
DEAD_GAP_DB = 25.0     # канал мёртв, если тише громкого на 25+ дБ (как в старом mono_fix)
FIX_FRAC = 0.95        # исправляем автоматически, если односторонних окон ≥ 95 % звучащих и все на одной стороне
NOISE_FRAC = 0.02      # менее 2 % односторонних окон — шум стыков, не дефект
EXIT = {"ok": 0, "fixable": 3, "blocked": 4, "silent": 5}


def _probe_channels(f: Path) -> int:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels",
                        "-of", "csv=p=0", str(f)], capture_output=True, text=True)
    try:
        return int(r.stdout.strip().split()[0])
    except (ValueError, IndexError):
        return 0


def _decode(f: Path, seconds: float | None = None) -> np.ndarray:
    """(N, 2) float32: реальные каналы c0 и c1, БЕЗ даунмикса (в критике и др. стоит -ac 1, он прячет дефект)."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(f)]
    if seconds:
        cmd += ["-t", str(seconds)]
    cmd += ["-vn", "-af", "pan=stereo|c0=c0|c1=c1", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    pcm = np.frombuffer(r.stdout, dtype=np.float32)
    return pcm[: pcm.size // 2 * 2].reshape(-1, 2)


def analyze(f: Path | str, seconds: float | None = None) -> dict:
    f = Path(f)
    ch = _probe_channels(f)
    base = {"file": str(f), "channels": ch}
    if ch == 0:
        return {**base, "verdict": "silent", "kind": "no_audio", "detail": "в файле нет звуковой дорожки"}
    if ch == 1:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"] if not seconds else
                             ["ffmpeg", "-v", "error", "-i", str(f), "-t", str(seconds), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True).stdout
        a = np.frombuffer(pcm, dtype=np.float32)
        rms = float(np.sqrt((a ** 2).mean())) if a.size else 0.0
        if 20 * np.log10(rms + 1e-9) < ACTIVE_DB:
            return {**base, "verdict": "silent", "kind": "silent", "detail": "дорожка моно и тихая"}
        return {**base, "verdict": "ok", "kind": "mono",
                "detail": "дорожка моно: плеер играет её в оба уха (проверять дальше нечего)"}
    pcm = _decode(f, seconds)
    hop = int(WIN_S * SR)
    n = pcm.shape[0] // hop
    if n < 3:
        return {**base, "verdict": "silent", "kind": "too_short", "detail": f"короче {3 * WIN_S:.1f} с"}
    w = pcm[: n * hop].reshape(n, hop, 2)
    db = 20 * np.log10(np.sqrt((w ** 2).mean(axis=1)) + 1e-9)       # (n, 2)
    loud, quiet = db.max(axis=1), db.min(axis=1)
    active = loud > ACTIVE_DB
    na = int(active.sum())
    if na == 0:
        return {**base, "verdict": "silent", "kind": "silent", "detail": f"нет окон громче {ACTIVE_DB:.0f} дБ"}
    one = active & (loud - quiet >= DEAD_GAP_DB)
    left_dead = one & (db[:, 0] < db[:, 1])    # левый тише → мёртв левый
    right_dead = one & (db[:, 1] < db[:, 0])
    frac = float(one.sum()) / na
    fl, fr = int(left_dead.sum()), int(right_dead.sum())
    mean_l, mean_r = float(db[active, 0].mean()), float(db[active, 1].mean())
    stats = {"active_windows": na, "one_sided_windows": int(one.sum()), "one_sided_frac": round(frac, 3),
             "left_dead_windows": fl, "right_dead_windows": fr,
             "mean_db_left": round(mean_l, 1), "mean_db_right": round(mean_r, 1)}
    # первая/последняя секунда одностороннего участка — для отчёта
    idx = np.flatnonzero(one)
    if idx.size:
        stats["one_sided_span_s"] = [round(float(idx[0]) * WIN_S, 1), round(float(idx[-1] + 1) * WIN_S, 1)]
    if frac < NOISE_FRAC:
        both = np.corrcoef(pcm[:, 0], pcm[:, 1])[0, 1] if pcm[:, 0].std() > 0 and pcm[:, 1].std() > 0 else 0.0
        kind = "dual_mono" if both > 0.999 else "stereo"
        return {**base, **stats, "verdict": "ok", "kind": kind,
                "detail": "каналы одинаковые (моно в двух каналах)" if kind == "dual_mono" else "настоящее стерео, оба канала звучат; не трогаем"}
    side = None
    if frac >= FIX_FRAC and (fl == 0 or fr == 0):
        side = "left" if fl else "right"       # какой канал мёртв
    if side:
        live = "c1" if side == "left" else "c0"
        return {**base, **stats, "verdict": "fixable", "kind": f"{side}_dead", "dead": side,
                "filter": f"pan=stereo|c0={live}|c1={live}",
                "detail": f"мёртв {'левый' if side == 'left' else 'правый'} канал на {frac:.0%} звучащих участков: звук идёт в одно ухо"}
    kind = "channel_swap" if fl and fr else "partial"
    return {**base, **stats, "verdict": "blocked", "kind": kind,
            "detail": ("каналы мёртвы по очереди (левый и правый на разных участках)" if kind == "channel_swap"
                       else f"канал мёртв только на части файла ({frac:.0%} звучащих окон): автоисправление нельзя — "
                            "это может быть панорама/стереоэффект или дефект стыка; решает человек")}


def filter_for(f: Path | str) -> str:
    """Фрагмент -af ДО экспорта. '' — трогать нечего. Бросает RuntimeError при блокирующем случае (не молчаливый успех)."""
    r = analyze(f, seconds=60)
    if r["verdict"] == "blocked":
        raise RuntimeError(f"звук {Path(f).name}: {r['detail']}")
    return r.get("filter", "")


def fix(src: Path | str, dst: Path | str) -> dict:
    """Копия с исправленным звуком (видео без перекодирования). Возвращает отчёт перепроверки; после исправления оба канала звучат."""
    r = analyze(src)
    if r["verdict"] == "blocked":
        raise RuntimeError(r["detail"])
    if r["verdict"] != "fixable":
        raise ValueError(f"исправлять нечего: {r['kind']}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", r["filter"], "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)], check=True)
    after = analyze(dst)
    if after["verdict"] != "ok":
        raise RuntimeError(f"после исправления звук всё ещё не в порядке: {after['detail']}")
    return after


def gate(f: Path | str, what: str = "ролик") -> dict:
    """Проверка ПОСЛЕ экспорта. fixable и blocked останавливают выдачу (sys.exit), ok проходит."""
    r = analyze(f)
    if r["verdict"] in ("fixable", "blocked"):
        sys.exit(f"ЗВУК В ОДНО УХО — {what} не выдавать: {r['detail']} ({f})")
    return r


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "check":
        r = analyze(argv[1])
        print(json.dumps(r, ensure_ascii=False) if "--json" in argv else f"{r['verdict']}/{r['kind']}: {r['detail']}")
        return EXIT[r["verdict"]]
    if len(argv) == 3 and argv[0] == "fix":
        try:
            r = fix(argv[1], argv[2])
        except ValueError as e:
            print(f"ничего исправлять не нужно: {e}")
            return 0
        except RuntimeError as e:
            print(f"НЕ ИСПРАВЛЕНО: {e}")
            return 4
        print(f"исправлено: {r['kind']}: {r['detail']}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
