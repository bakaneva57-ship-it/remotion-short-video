#!/usr/bin/env python3
"""Микс планов для подкаста с двумя говорящими (10.11.2026): горизонтальный ролик 1280×720 без пауз → вертикальная база 1080×1920,
где крупный план говорящего (solo) чередуется с планом «двое друг над другом» (split). Кто говорит — по движению головы в кадре (кто двигается больше).
Использование: python3 tools/mix_layout.py <широкий.mp4> <база.mp4> [--json план.json]"""
import argparse
import json
import subprocess
import sys

import numpy as np

W, H = 320, 180
BOX = {"w": (45, 35, 95, 85), "m": (190, 30, 245, 80)}  # x0, y0, x1, y1 голов на кадре 320×180 (камера неподвижна): она слева, он справа
X = {"w": 293, "m": 880}  # центры в исходном кадре 1280 для crop
SPLIT = (293, 880)


def speakers(video: str, fps: int = 10) -> tuple[np.ndarray, float]:
    """Для каждых 0,1 с: 'w' (она) или 'm' (он) — по высоте голоса: у него ~90–130 Гц, у неё ~165–200 Гц (окно 1,2 с, порог 150 Гц, нужно ≥ 6 звонких кадров)."""
    import essentia.standard as es
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    fs, hop, sr = 2048, 512, 16000
    P, Wn, Sp = es.PitchYinFFT(frameSize=fs, sampleRate=sr), es.Windowing(type="hann"), es.Spectrum()
    f0, conf = [], []
    for fr in es.FrameGenerator(a, frameSize=fs, hopSize=hop):
        p, c = P(Sp(Wn(fr)))
        f0.append(p)
        conf.append(c)
    f0, conf = np.array(f0), np.array(conf)
    fps_f = sr / hop
    dur = len(a) / sr
    n = int(dur * fps)
    who = np.empty(n, dtype="<U1")
    last = "m"
    for k in range(n):
        t = k / fps
        i, j = int((t - 0.6) * fps_f), int((t + 0.6) * fps_f)
        i = max(i, 0)
        m = (conf[i:j] > 0.7) & (f0[i:j] > 70) & (f0[i:j] < 400)
        if m.sum() >= 6:
            last = "w" if np.median(f0[i:j][m]) > 150 else "m"
        who[k] = last
    return who, dur


def plan(who: np.ndarray, dur: float, fps: int = 10, solo: tuple = (5.0, 8.0), split_len: float = 3.0, hook: float = 4.5) -> list[dict]:
    """Список планов [{from,to,layout,x}]: хук — крупно говорящего (≥ hook с); дальше solo 5–8 с, потом «двое» 3 с; смена говорящего длиннее 2 с — крупный план нового.
    Любой план ≥ 2,5 с, без мигания."""
    def at(t):
        return str(who[min(int(t * fps), len(who) - 1)])

    segs, t, n = [], 0.0, 0
    while t < dur - 0.05:
        n += 1
        if n == 1:
            L = hook
        else:
            L = solo[0] + (solo[1] - solo[0]) * ((n * 37) % 10) / 10
        end = min(t + L, dur)
        seg = who[int(t * fps):max(int(end * fps), int(t * fps) + 1)]
        cur = "w" if np.mean(seg == "w") > 0.5 else "m"  # кто говорит большую часть плана
        if dur - end < 2.5:
            end = dur
        segs.append({"from": round(t, 2), "to": round(end, 2), "layout": "solo", "x": X[cur]})
        t = end
        if t >= dur - 0.05:
            break
        end = min(t + split_len, dur)
        if dur - end < 2.5:
            end = dur
        segs.append({"from": round(t, 2), "to": round(end, 2), "layout": "split", "x": 0})
        t = end
    return segs


def build(wide: str, out: str, segs: list[dict]) -> None:
    # координаты заданы для кадра 1280×720; для 1080p (HQ, 13.11) всё умножаем на k = ширина/1280
    wpx = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of", "csv=p=0", wide], capture_output=True, text=True, check=True).stdout.strip())
    k = wpx / 1280
    cl = lambda v, lo, hi: int(round(max(lo, min(hi, v)) * k))
    CW, CH, CW2 = round(405 * k), round(720 * k), round(810 * k)
    parts, ins = [], []
    for i, s in enumerate(segs):
        tr = f"trim={s['from']}:{s['to']},setpts=PTS-STARTPTS"
        if s["layout"] == "solo":
            parts.append(f"[v{i}]{tr},crop={CW}:{CH}:{cl(s['x'] - 202, 0, 875)}:0,scale=1080:1920:flags=lanczos,setsar=1[s{i}]")
        else:
            a, b = (cl(x - 405, 0, 470) for x in SPLIT)
            parts.append(f"[v{i}]{tr},split[a{i}][b{i}];[a{i}]crop={CW2}:{CH}:{a}:0,scale=1080:960:flags=lanczos[t{i}];[b{i}]crop={CW2}:{CH}:{b}:0,scale=1080:960:flags=lanczos[u{i}];[t{i}][u{i}]vstack,setsar=1[s{i}]")
        ins.append(f"[v{i}]")
    graph = f"[0:v]split={len(segs)}{''.join(ins)};" + ";".join(parts) + ";" + "".join(f"[s{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wide, "-filter_complex", graph, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("wide")
    ap.add_argument("out")
    ap.add_argument("--json")
    a = ap.parse_args()
    who, dur = speakers(a.wide)
    segs = plan(who, dur)
    if a.json:
        json.dump(segs, open(a.json, "w"), ensure_ascii=False)
    print(f"планов: {len(segs)}, кто говорит: женщина {np.mean(who == 'w'):.0%}", file=sys.stderr)
    build(a.wide, a.out, segs)
