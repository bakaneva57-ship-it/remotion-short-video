"""Сборка сплит-монтажа «Курчанов» (финал v8, 28.10.2026): экран по умолчанию 50/50 (лицо сверху, вставка снизу, шов y=640),
иногда вставка на весь экран (в рецепте пятым элементом "full"), тогда подпись уходит с шва на y=700 меньшим кеглем.
Лицо в одной позиции, кадровая точность звука и видео, границы вставок по словам и по границам тейков, подписи по слову.
Запуск (полный рецепт и шаги: projects/kurchanov/PLAYBOOK.md):
  .venv/bin/python scripts/build_kurchanov2.py [--redo] [--max=36] [--name=...]
      [--recipe=projects/kurchanov/data/recipe-v8.json] [--plan=projects/kurchanov/data/plan.json]
      [--src=public/kurchanov/src.mp4] [--clips=public/kurchanov/clips] [--out=~/Movies/Ролики/ПАПКА] [--work=work/kurchanov/v2]
Без --recipe берётся список вставок, зашитый ниже (v8 «Курчанов»); для нового ролика сделайте свой recipe.json."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
from paths import PROJECTS, RENDERS
def arg(name, default=None):
    return next((a.split("=", 1)[1] for a in sys.argv if a.startswith(name + "=")), default)
K = Path(arg("--clips", ROOT / "public/kurchanov/clips")).expanduser()
SRC = Path(arg("--src", ROOT / "public/kurchanov/src.mp4")).expanduser()
RECIPE = json.load(open(arg("--recipe"))) if arg("--recipe") else None
W_, H_ = 720, 1280
SEAM = 640; INS_H = H_ - SEAM
FPS = 30
OUT = Path(arg("--out", RENDERS / "КАК КУРЧАНОВ")).expanduser()
from paths import WORK as _W  # noqa: E402
WORK = Path(arg("--work", str(_W / "kurchanov" / "v2"))); (WORK / "shots").mkdir(exist_ok=True, parents=True); (WORK / "caps").mkdir(exist_ok=True)
plan = json.load(open(arg("--plan", PROJECTS / "kurchanov/data/plan.json")))
REDO = "--redo" in sys.argv
MAXT = next((float(a.split("=")[1]) for a in sys.argv if a.startswith("--max=")), None)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(" ".join(map(str, cmd))[:400]); print(r.stderr[-800:]); sys.exit(1)
fr = lambda t: round(t * FPS) / FPS

# 1. кадровая сетка: старт источника и длительность каждого куска кратны 1/30
segs = plan["segs"]; old_T = 0.0; q = []; newT = 0.0
for s in segs:
    n = max(1, round(s["dur"] * FPS)); a = fr(s["src0"])
    q.append(dict(a=a, n=n, old=old_T, new=newT)); old_T += s["dur"]; newT += n / FPS
TOTAL = newT
def shift(t):
    for i, s in enumerate(q):
        nxt = q[i + 1]["old"] if i + 1 < len(q) else 1e9
        if s["old"] <= t < nxt: return t + (s["new"] - s["old"])
    return t

face = WORK / "face.mp4"
if REDO or not face.exists():
    parts, ins = [], []
    for i, s in enumerate(q):
        d = s["n"] / FPS
        parts.append(f"[0:v]trim=start_frame={round(s['a']*FPS)}:end_frame={round(s['a']*FPS)+s['n']},setpts=PTS-STARTPTS[v{i}];"
                     f"[0:a]atrim=start={s['a']:.5f}:duration={d:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={d-0.006:.4f}:d=0.006[a{i}]")
        ins.append(f"[v{i}][a{i}]")
    fg = ";".join(parts) + ";" + "".join(ins) + f"concat=n={len(q)}:v=1:a=1[v][a]"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-filter_complex", fg, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(face)])
vd = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", str(face)]))
ad = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=duration", "-of", "csv=p=0", str(face)]))
TOTAL = min(TOTAL, int(min(vd, ad) * FPS) / FPS)  # последний тейк упирается в конец исходника
print(f"лицо: видео {vd:.3f} звук {ad:.3f} план {TOTAL:.3f} (разница видео-звук {1000*(vd-ad):.0f} мс)")

# 2. вставки: (файл, обрезка полей, режим, cx, cy, zoom). Всегда сплит 50/50, вставок во весь экран нет
CL = {
 "yar":   ("yarushin.mp4", "crop=1416:1080:246:0", "h", .50, .50, 1.0),
 "pug":   ("pugacheva.mp4", "crop=1440:1080:0:0", "h", .50, .50, 1.0),
 "fred":  ("queen.mp4", "crop=1320:1080:80:0", "h", .50, .45, 1.0),
 "rick":  ("rick.mp4", "crop=1440:1080:240:0", "h", .45, .40, 1.0),
 "nir":   ("nirvana.mp4", "crop=1396:1080:268:0", "h", .50, .50, 1.0),
 "kh":    ("cand/kdp.mp4", "crop=404:720:438:0", "fit", .50, .50, 1.0),
 "disco": ("cand2/disco.mp4", "", "h", .50, .50, 1.0),
 "thr":   ("cand2/thriller.mp4", "", "h", .50, .50, 1.0),
 "hp1":   ("free/hp_city1.mp4", "", "h", .62, .50, 1.0),
 "hp2":   ("free/hp_city2.mp4", "", "h", .52, .50, 1.0),
 "hp3":   ("free/hp_city3.mp4", "", "h", .70, .50, 1.0),
 "car1":  ("free/car1.mp4", "", "h", .55, .50, 1.0),
 "car2":  ("free/car2.mp4", "", "h", .50, .50, 1.0),
 "reelA": ("free/reel_girl.mp4", "", "v", .50, .30, 1.0),
 "reelB": ("free/reel_guy.mp4", "", "h", .72, .45, 1.0),
 "korzh": ("cand3/korzh.mp4", "", "h", .50, .50, 1.0),
 "bcrowd":("cand3/basta.mp4", "", "h", .50, .50, 1.0),
 "bsing": ("cand3/basta.mp4", "", "h", .50, .50, 1.0),
 "owl":   ("assoc/chgk2.mp4", "", "h", .50, .50, 1.0),
 "scroll": ("cand5/scroll.mp4", "", "h", .45, .50, 1.0),
 "mumiy": ("cand5/mumiy.mp4", "crop=1440:1080:0:0", "h", .50, .45, 1.0),
 "kirk":  ("cand5/kirk2.mp4", "", "h", .50, .45, 1.0),
 "morg":  ("cand5/morg.mp4", "", "h", .50, .45, 1.0),
 "frustr": ("free/frustr.mp4", "", "h", .50, .50, 1.0),
 "scott": ("assoc/unfair_scott.mp4", "", "h", .50, .50, 1.0),
}
for c in ("view1", "followers", "repeat"):
    CL[c] = (f"cards2/{c}.mp4", "", "h", .50, .50, 1.0)
for c in ("cta_phone", "cta_free", "cta_fan", "cta_link", "khaby_triple", "cta_insta"):
    CL[c] = (f"cards3/{c}.mp4", "", "h", .50, .50, 1.0)
words = [dict(w, t=shift(w["t"]), e=shift(w["e"])) for w in plan["words"]]
SEGT = [shift(sg["t0"]) if False else sg["t0"] for sg in plan["segs"][1:]]   # границы тейков (склейки лица) совпадают со сменой вставки
# ключ (время) -> слово-якорь или "SEG" (граница тейка)
BT = {3.6: "сделать", 5.6: "на", 7.1: "SEG", 9.4: "SEG", 13.3: "а", 16.1: "SEG", 18.83: "SEG", 20.6: "радио", 21.63: "SEG", 23.6: "в",
      24.5: "на", 26.13: "SEG", 27.6: "хитом", 31.6: "это", 32.9: "хочется", 33.9: "переслушивать", 34.87: "SEG", 40.3: "но",
      41.0: "написать", 45.0: "это", 47.3: "чем", 49.2: "SEG", 51.8: "лояльности", 54.9: "вам", 57.6: "SEG", 61.4: "он",
      63.8: "очень", 67.3: "был", 69.23: "SEG", 72.1: "выслать", 75.13: "SEG", 77.4: "в"}
def snap(t):
    w0 = BT.get(t)
    if w0 == "SEG": return fr(min(SEGT, key=lambda x: abs(x - t)))
    c = [w for w in words if w["w"] == w0 and abs(w["t"] - t) < 2.5]
    if not c: return fr(t)
    return fr(min(c, key=lambda w: abs(w["t"] - t))["t"] - 0.03)
# [конец (ключ), клип|None (лицо ≤3 с), откуда в клипе]
SH = [
 [3.6, "yar", 13.0], [5.6, "yar", 22.0], [7.1, None, 0],
 [9.4, "scroll", 2.0], [13.3, "mumiy", 0.3], [16.1, "korzh", 8.0],
 [18.83, "frustr", 2.5], [20.6, "car1", 3.0], [21.63, "car2", 1.0],
 [23.6, "disco", 38.0], [24.5, "thr", 22.0], [26.13, "fred", 29.0], [27.6, "fred", 33.0],
 [31.6, "kirk", 20.0], [32.9, "hp1", 4.0], [33.9, "hp2", 3.0], [34.87, "hp3", 1.0],
 [40.3, "scott", 0.0], [41.0, None, 0], [45.0, "morg", 22.5], [47.3, None, 0], [49.2, "girls", 0],
 [51.8, "bcrowd", 30.5], [54.9, "bsing", 48.0], [57.6, "kh_a", 0],
 [61.4, "kh_b", 0], [63.8, "kh_c", 0], [67.3, "kh_rich", 0], [69.23, "kh_d", 0],
 [72.1, "kh_e", 0], [75.13, "kh_f", 0], [77.4, "kh_g", 0], [999, "cta_insta", 0.0],
]
if RECIPE:
    CL.update({k: tuple(v) for k, v in RECIPE["CL"].items()})
    BT = {float(k): v for k, v in RECIPE["BT"].items()}
    SH = [list(x) for x in RECIPE["SH"]]
shots = []; prev = 0.0
for key, clip, cs, *fl in SH:
    end = snap(key) if key < 900 else TOTAL
    shots.append([prev, end, clip, cs, bool(fl and fl[0])]); prev = end
shots[-1][1] = TOTAL
shots = [[fr(a), fr(b), *r] for a, b, *r in shots]
for i in range(1, len(shots)): shots[i][0] = shots[i - 1][1]
shots = [s for s in shots if s[1] > s[0] + 1e-6]
if MAXT: shots = [s for s in shots if s[0] < MAXT]; shots[-1][1] = min(shots[-1][1], MAXT)
END = shots[-1][1]

PAIRS = {  # две вертикальные вставки 9:16 рядом: фигура целиком, без блюра
 "kh_a": [("kh/JG8sEqHWkVg.mp4", 6.6), ("kh/NDlpxldgeUE.mp4", 1.5)],
 "kh_b": [("cand/kdp.mp4", 28.0), ("kh/D0JOpXrkVf8.mp4", 8.0)],
 "kh_c": [("cand/kdp.mp4", 35.0), ("kh/yFVeUtw5Pq4.mp4", 15.0)],
 "kh_rich": [("kh/3CTf_PkIKs4.mp4", 22.0), ("kh/pQk0JaepR88.mp4", 12.0)],
 "kh_d": [("kh/g5HYxbmMJfE.mp4", 14.0), ("kh/lkmxe-ClUNU.mp4", 16.5)],
 "kh_e": [("kh/Qt8it-fn-g4.mp4", 27.0), ("kh/ZYj75u5KWnI.mp4", 12.0)],
 "kh_f": [("kh/ipve02dkw6g.mp4", 16.0), ("kh/2jY48x6-7wQ.mp4", 12.0)],
 "kh_g": [("kh/ouQcbaYAocA.mp4", 12.0), ("kh/JQCvd74suZ4.mp4", 2.0)],
 "girls": [("free/reel_girl.mp4", 3.0), ("free/reel_girl2.mp4", 3.0)],
}
if RECIPE: PAIRS = {k: [tuple(x) for x in v] for k, v in RECIPE["PAIRS"].items()}
def graph(clip, cs, full=False):
    strip = f"[0:v]crop={W_}:{SEAM}:0:240,setsar=1[f]"
    if clip in PAIRS:
        (f1, s1), (f2, s2) = PAIRS[clip]
        fg = (f"[1:v]{'crop=404:720:438:0,' if 'kdp' in f1 else ''}scale=360:{INS_H},setsar=1,fps={FPS}[a];[2:v]scale=360:{INS_H},setsar=1,fps={FPS}[b];[a][b]hstack[i]")
        return [(f1, s1), (f2, s2)], f"{strip};{fg};[f][i]vstack[o]"
    if clip is None:
        return None, (f"[0:v]crop={W_}:1040:0:240,split[a][b];[b]crop={W_}:2:0:1038,scale={W_}:{H_-1040}[e];[a][e]vstack,setsar=1[o]")
    fn, pre, mode, cx, cy, z = CL[clip]
    pre = (pre + ",") if pre else ""
    oh = H_ if full else INS_H; ar = W_ / oh
    if mode == "fit":
        fg = (f"[1:v]{pre}split[a][b];[a]scale={W_}:{oh}:force_original_aspect_ratio=increase,crop={W_}:{oh},boxblur=18:6,eq=brightness=-0.12[bg];"
              f"[b]scale=-2:{oh}[fgv];[bg][fgv]overlay=(W-w)/2:0,fps={FPS},setsar=1[i]")
        return [(fn, cs)], f"{strip};{fg};[f][i]vstack[o]"
    if mode == "h": cr = f"crop=ih/{z}*{ar:.5f}:ih/{z}:(iw-ih/{z}*{ar:.5f})*{cx}:(ih-ih/{z})*{cy}"
    else:           cr = f"crop=iw/{z}:iw/{z}/{ar:.5f}:(iw-iw/{z})*{cx}:(ih-iw/{z}/{ar:.5f})*{cy}"
    ins = f"[1:v]{pre}{cr},scale={W_}:{oh}:flags=lanczos,fps={FPS},setsar=1[i]"
    if full: return [(fn, cs)], ins.replace("[i]", "[o]")
    return [(fn, cs)], f"{strip};{ins};[f][i]vstack[o]"

files = []
for n, (a, b, clip, *r) in enumerate(shots):
    f = WORK / "shots" / f"{n:03d}.mp4"; files.append(f)
    if f.exists() and not REDO: continue
    src, fg = graph(clip, r[0] if r else 0, bool(len(r) > 1 and r[1]))
    dur = b - a
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.5f}", "-t", f"{dur:.5f}", "-i", str(face)]
    for fn_, ss_ in (src or []): cmd += ["-ss", f"{ss_:.3f}", "-t", f"{dur:.5f}", "-i", str(K / fn_)]
    cmd += ["-filter_complex", fg, "-map", "[o]", "-an", "-r", str(FPS), "-frames:v", str(round(dur * FPS)),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(f)]
    run(cmd)
print("кадры:", len(shots))
for i, sh in enumerate(shots): print(f"  {i:2d} {sh[0]:6.2f}-{sh[1]:6.2f} {sh[2] or 'лицо'}")
(WORK / "shots.txt").write_text("".join(f"file '{p}'\n" for p in files))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(WORK / "shots.txt"), "-c", "copy", str(WORK / "video_nocap.mp4")])

# 3. подписи по одному слову, одна линия y=490 во всех кадрах, не на лице
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
def render_word(txt, path, size=64, track=-2.2, y=None):
    y = SEAM if y is None else y
    font = ImageFont.truetype(FONT, size, index=1)
    adv = [font.getlength(c) + track for c in txt]; x = (W_ - sum(adv)) / 2
    layer = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); sh = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(layer), ImageDraw.Draw(sh)
    for c, a in zip(txt, adv):
        d.text((x, y), c, font=font, fill=(255, 255, 255, 255), anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0, 90))
        ds.text((x, y + 3), c, font=font, fill=(0, 0, 0, 230), anchor="lm"); x += a
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), layer).save(path)
blank = WORK / "caps/blank.png"; Image.new("RGBA", (W_, H_), (0, 0, 0, 0)).save(blank)
words = [w for w in words if w["t"] < END]
lines, cur = [], 0.0
for i, w in enumerate(words):
    p = WORK / f"caps/{i:03d}.png"
    in_full = any(sh[0] <= w["t"] + 0.05 < sh[1] and len(sh) > 4 and sh[4] for sh in shots)   # на полноэкранной вставке подпись ниже шва и мельче
    if REDO or not p.exists(): render_word(w["w"], p, size=54 if in_full else 64, y=700 if in_full else SEAM)
    nxt = words[i + 1]["t"] if i + 1 < len(words) else END
    end = nxt if nxt - w["e"] < 0.3 else min(w["e"] + 0.15, nxt)
    if w["t"] > cur + 0.001: lines += [f"file '{blank}'", f"duration {w['t']-cur:.3f}"]
    lines += [f"file '{p}'", f"duration {end-w['t']:.3f}"]; cur = end
if cur < END: lines += [f"file '{blank}'", f"duration {END-cur:.3f}"]
lines.append(f"file '{blank}'")
(WORK / "caps.txt").write_text("\n".join(lines) + "\n")

# 4. финал
chain = (ROOT / "models/voice-chain.txt").read_text().strip() + ",loudnorm=I=-16:TP=-1.5:LRA=11"
name = next((a.split("=")[1] for a in sys.argv if a.startswith("--name=")), "kurchanov-v2")
final = OUT / f"{name}.mp4"
run(["ffmpeg", "-v", "error", "-y", "-i", str(WORK / "video_nocap.mp4"), "-f", "concat", "-safe", "0", "-i", str(WORK / "caps.txt"), "-i", str(face),
     "-filter_complex", f"[1:v]fps={FPS},format=rgba[c];[0:v][c]overlay=shortest=1:format=auto,format=yuv420p[v];[2:a]{chain}[a]",
     "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-t", f"{END:.3f}", str(final)])
print("готово:", final, f"{END:.2f} с")
