"""Склейка дублей по списку кусков + цветокор/кожа. python3 cut.py v1
Читает edl/<v>.json: [["IMG_1591", 0.0, 6.0], ...] (секунды исходника), пишет out/<v>-cut.mp4 (1080x1920, 30 fps).
Внутри каждого куска паузы > 0.35 с ужимаются до 0.12 с (по тишине), стыки — микро-фейд звука 15 мс, без щелчков."""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
GRADE = "bilateral=sigmaS=8:sigmaR=0.07,hqdn3d=3:2:3:3,eq=contrast=1.07:saturation=1.1:gamma=0.97:brightness=0.015,colorbalance=rs=0.02:bs=-0.02:rm=0.02,unsharp=3:3:0.25"


def silences(src, t0, t1):
    log = subprocess.run(["ffmpeg", "-ss", str(t0), "-to", str(t1), "-i", src, "-af",
                          "silencedetect=n=-38dB:d=0.35", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def pieces(src, t0, t1):
    """Кусок t0..t1 без пауз между словами > 0.3 с (по таймкодам слов Whisper, оставляем 0.08 с)."""
    from words import words
    ws = [w for w in words(Path(src).stem) if w["s"] >= t0 - 0.05 and w["e"] <= t1 + 0.3]
    out, pos = [], t0
    for a, b in zip(ws, ws[1:]):
        if b["s"] - a["e"] > 0.3:
            out.append((pos, a["e"] + 0.1))
            pos = b["s"] - 0.08
    out.append((pos, t1))
    return [(a, b) for a, b in out if b - a > 0.12]


def main(v):
    edl = json.load(open(HERE / "edl" / f"{v}.json"))
    tmp = HERE / "tmp" / v
    tmp.mkdir(parents=True, exist_ok=True)
    parts = []
    for name, t0, t1 in edl:
        src = str(HERE / "src" / f"{name}.MOV")
        for a, b in pieces(src, t0, t1):
            p = tmp / f"{len(parts):03d}.mp4"
            d = b - a
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", src, "-t", f"{d:.3f}",
                            "-vf", f"scale=1080:1920,fps=30,{GRADE}",
                            "-af", f"afade=t=in:d=0.015,afade=t=out:st={d-0.015:.3f}:d=0.015",
                            "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "aac", "-ar", "48000",
                            "-b:a", "192k", str(p)], check=True)
            parts.append(p)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    (HERE / "out").mkdir(exist_ok=True)
    dst = HERE / "out" / f"{v}-cut.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", str(dst)], check=True)
    print(dst, len(parts), "кусков")


if __name__ == "__main__":
    main(sys.argv[1])
