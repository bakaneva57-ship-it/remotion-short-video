"""Сборка ролика «Курчанов»: сплит (лицо сверху, вставка снизу), подписи по одному слову.
Запуск из корня проекта: .venv/bin/python scripts/build_kurchanov.py [--shots-only]
Нужны: public/kurchanov/src.mp4 (исходник 720x1280), public/kurchanov/clips/*.mp4, projects/kurchanov/{plan,shots}.json"""
import json, subprocess, sys, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
from paths import PROJECTS, RENDERS
K = ROOT / "public/kurchanov"
W_, H_ = 720, 1280
STRIP_H, INS_H = 448, 832
OUT = RENDERS / "КАК КУРЧАНОВ"
from paths import WORK as _W  # noqa: E402
WORK = _W / "kurchanov"; WORK.mkdir(exist_ok=True, parents=True)
(WORK / "shots").mkdir(exist_ok=True); (WORK / "caps").mkdir(exist_ok=True)
plan = json.load(open(PROJECTS / "kurchanov/data/plan.json"))
cfg = json.load(open(PROJECTS / "kurchanov/data/shots.json"))
TOTAL = plan["total"]

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(" ".join(map(str, cmd))[:300]); print(r.stderr[-800:]); sys.exit(1)

# 1. лицо: куски из исходника подряд, на стыках 6 мс затухания
face = WORK / "face.mp4"
if not face.exists() or "--redo-face" in sys.argv:
    parts, ins = [], []
    for i, s in enumerate(plan["segs"]):
        a, d = s["src0"], s["dur"]
        parts.append(f"[0:v]trim=start={a}:duration={d},setpts=PTS-STARTPTS,fps=30[v{i}];"
                     f"[0:a]atrim=start={a}:duration={d},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={d-0.006:.3f}:d=0.006[a{i}]")
        ins.append(f"[v{i}][a{i}]")
    fg = ";".join(parts) + ";" + "".join(ins) + f"concat=n={len(plan['segs'])}:v=1:a=1[v][a]"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(K / "src.mp4"), "-filter_complex", fg, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(face)])
    print("лицо готово")

# 2. кадры
shots = cfg["shots"]; shots[-1][1] = TOTAL
for i in range(1, len(shots)): shots[i][0] = shots[i - 1][1]  # без щелей и наложений
pre = cfg["precrop"]
FACE_STRIP = f"crop={W_}:{STRIP_H}:0:270"
ZOOM = "scale=972:1728,crop=720:1280:126:130"
def vf_for(sh):
    a, b, mode = sh[0], sh[1], sh[2]
    if mode == "face": return None, "[0:v]null[o]"
    if mode == "zoom": return None, f"[0:v]{ZOOM}[o]"
    clip, cs = sh[3], sh[4]
    pc = pre.get(clip, "")
    pcs = (pc + ",") if pc else ""
    if mode == "split":
        ins = f"[1:v]{pcs}scale={W_}:{INS_H}:force_original_aspect_ratio=increase,crop={W_}:{INS_H},fps=30,setsar=1[i]"
        return (clip, cs), f"[0:v]{FACE_STRIP},setsar=1[f];{ins};[f][i]vstack[o]"
    ins = f"[1:v]{pcs}scale={W_}:{H_}:force_original_aspect_ratio=increase,crop={W_}:{H_},fps=30,setsar=1[o]"
    return (clip, cs), ins
shot_files = []
for n, sh in enumerate(shots):
    a, b = sh[0], sh[1]
    f = WORK / "shots" / f"{n:03d}.mp4"
    shot_files.append(f)
    if f.exists() and "--redo-shots" not in sys.argv: continue
    src, fg = vf_for(sh)
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b-a:.3f}", "-i", str(face)]
    if src: cmd += ["-ss", f"{src[1]:.3f}", "-t", f"{b-a:.3f}", "-i", str(K / "clips" / f"{src[0]}.mp4")]
    cmd += ["-filter_complex", fg, "-map", "[o]", "-an", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(f)]
    run(cmd)
print("кадры готовы:", len(shots))
(WORK / "shots.txt").write_text("".join(f"file '{p}'\n" for p in shot_files))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(WORK / "shots.txt"), "-c", "copy", str(WORK / "video_nocap.mp4")])
if "--shots-only" in sys.argv: sys.exit(0)

# 3. подписи: по одному слову, Helvetica Neue Bold, плотный трекинг, на стыке сплита
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
def mode_at(t):
    for sh in shots:
        if sh[0] <= t < sh[1]: return sh[2]
    return "face"
def render_word(txt, mode, path):
    size, y, track = (64, 445, -2.2)
    if mode in ("face", "zoom"): size, y = 64, 790
    if mode == "ins": size, y = 44, 640
    font = ImageFont.truetype(FONT, size, index=1)
    adv = [font.getlength(c) + track for c in txt]
    w = sum(adv); x0 = (W_ - w) / 2
    layer = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    sh_l = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(layer), ImageDraw.Draw(sh_l)
    x = x0
    for c, a in zip(txt, adv):
        d.text((x, y), c, font=font, fill=(255, 255, 255, 255), anchor="lm")
        ds.text((x, y + 3), c, font=font, fill=(0, 0, 0, 150), anchor="lm")
        x += a
    sh_l = sh_l.filter(ImageFilter.GaussianBlur(7))
    Image.alpha_composite(sh_l, layer).save(path)
blank = WORK / "caps/blank.png"; Image.new("RGBA", (W_, H_), (0, 0, 0, 0)).save(blank)
words = plan["words"]; lines, cur = [], 0.0
for i, w in enumerate(words):
    p = WORK / f"caps/{i:03d}.png"
    render_word(w["w"], mode_at(w["t"] + 0.05), p)
    nxt = words[i + 1]["t"] if i + 1 < len(words) else TOTAL
    end = nxt if nxt - w["e"] < 0.3 else min(w["e"] + 0.15, nxt)
    if w["t"] > cur + 0.001: lines += [f"file '{blank}'", f"duration {w['t']-cur:.3f}"]
    lines += [f"file '{p}'", f"duration {end-w['t']:.3f}"]
    cur = end
if cur < TOTAL: lines += [f"file '{blank}'", f"duration {TOTAL-cur:.3f}"]
lines.append(f"file '{blank}'")
(WORK / "caps.txt").write_text("\n".join(lines) + "\n")

# 4. финал: видео + подписи + очищенный голос
chain = (ROOT / "models/voice-chain.txt").read_text().strip() + ",loudnorm=I=-16:TP=-1.5:LRA=11"
OUT.mkdir(parents=True, exist_ok=True)
name = next((a.split("=")[1] for a in sys.argv if a.startswith("--name=")), "kurchanov-черновик")
final = OUT / f"{name}.mp4"
run(["ffmpeg", "-v", "error", "-y", "-i", str(WORK / "video_nocap.mp4"), "-f", "concat", "-safe", "0", "-i", str(WORK / "caps.txt"), "-i", str(face),
     "-filter_complex", f"[1:v]fps=30,format=rgba[c];[0:v][c]overlay=shortest=1:format=auto,format=yuv420p[v];[2:a]{chain}[a]",
     "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", str(final)])
print("готово:", final)
