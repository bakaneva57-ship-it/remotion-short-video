"""Нарезка «Курчанов» v3: границы по ЗВУКУ, а не по таймкодам расшифровки (они неточные на 0,1-0,5 с).
1) энергия звука исходника по 10 мс; начало и конец речи каждого куска ищутся по реальной энергии (> THR дБ);
2) внутри куска тишина >= SIL режется, оставляя по PAD с каждой стороны;
3) точка разреза подбирается из узкого окна у границы речи по похожести кадров лица (минимум скачка) и минимуму паузы;
4) всё на сетке кадров 1/30 с.
Запуск: .venv/bin/python scripts/kurchanov_cuts.py <a.json> <takes.json> <src.mp4> <out plan.json>"""
import json, re, subprocess, sys
import numpy as np

FPS = 30
words = json.load(open(sys.argv[1])); takes = json.load(open(sys.argv[2]))["takes"]
SRC, OUT = sys.argv[3], sys.argv[4]
THR, SIL, PAD, WIN = 0.5, 0.20, 0.05, 0.12      # дБ, мин. внутренняя пауза, запас у речи, окно кандидатов
LAMBDA = 30.0
FIX = {"рилз": "рилс", "рил": "рилс"}
W = [(w["startMs"] / 1000, w["endMs"] / 1000, w["text"]) for w in words]
clean = lambda t: re.sub(r"[.,!?—:;…]", "", t.strip()).lower()
filler = lambda t: (not t) or re.fullmatch(r"[эм-]+|а-а+|аа+|э-э.*", t)
fr = lambda t: round(t * FPS) / FPS

SRC_DUR = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", SRC]))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
# речь по Silero VAD (models/silero_vad.onnx, MIT): вдохи, шум комнаты и щелчки речью не считаются
import onnxruntime as ort
_sess = ort.InferenceSession(str(__import__("pathlib").Path(__file__).resolve().parent.parent / "models/silero_vad.onnx"), providers=["CPUExecutionProvider"])
_state = np.zeros((2, 1, 128), dtype=np.float32); _ctx = np.zeros((1, 64), dtype=np.float32); _probs = []
for k in range(0, len(x) - 512, 512):
    inp = np.concatenate([_ctx, x[k:k + 512].astype(np.float32)[None]], axis=1)
    out, _state = _sess.run(None, {"input": inp, "state": _state, "sr": np.array(16000, dtype=np.int64)})
    _ctx = inp[:, -64:]; _probs.append(float(out[0][0]))
P = np.array(_probs)                                          # вероятность речи на 32 мс
VAD_T = 0.5
N10 = int(len(x) / 160)
SPEECH = np.array([P[min(len(P) - 1, int(i * 0.01 / 0.032))] > VAD_T for i in range(N10)])
SPEECH = SPEECH | np.roll(SPEECH, 3) | np.roll(SPEECH, -3)    # запас на смычные/свистящие на краях слов
E = SPEECH.astype(float)                                       # для совместимости ниже
fi = lambda t: int(round(t * 100))
def speech(i): return bool(SPEECH[i])

def first_speech(t0, t1):
    """первое время в [t0,t1], где речь держится >=3 кадров (30 мс)"""
    for i in range(max(0, fi(t0)), min(len(E) - 3, fi(t1))):
        if speech(i) and speech(i + 1) and speech(i + 2): return i / 100
    return None
def last_speech(t0, t1):
    for i in range(min(len(E) - 1, fi(t1)), max(2, fi(t0)), -1):
        if speech(i) and speech(i - 1) and speech(i - 2): return (i + 1) / 100
    return None

# 1. слова тейка -> куски речи; внутри куска режем акустические паузы >= SIL
parts = []    # (take_id, speech_start, speech_end, [word idx])
for tk in takes:
    a, b = tk["src"]
    idx = [i for i, w in enumerate(W) if a - 0.03 <= w[0] <= b and not filler(clean(w[2]))]
    fs, le = W[idx[0]][0], W[idx[-1]][1]
    pe_prev = W[idx[0] - 1][1] if idx[0] > 0 else 0.0            # конец предыдущего слова (в т.ч. паразитов) в исходнике
    ns_next = W[idx[-1] + 1][0] if idx[-1] + 1 < len(W) else 1e9
    s0 = first_speech(max(fs - 0.5, pe_prev + 0.02), fs + 0.3) or fs
    e0 = min(last_speech(le - 0.3, min(le + 0.5, ns_next - 0.02)) or le, SRC_DUR - 0.12)
    sil = []; run = None
    for i in range(fi(s0), min(fi(e0), len(E))):
        if not speech(i):
            if run is None: run = i
        else:
            if run is not None and (i - run) / 100 >= SIL: sil.append((run / 100, i / 100))
            run = None
    cuts = [s0] + [v for a_, b_ in sil for v in (a_, b_)] + [e0]
    for k in range(0, len(cuts), 2):
        ps, pe = cuts[k], cuts[k + 1]
        wi = [i for i in idx if ps - 0.12 <= (W[i][0] + W[i][1]) / 2 <= pe + 0.12]
        if wi: parts.append((tk["id"], ps, pe, wi))
print(f"кусков речи: {len(parts)} (внутренних пауз срезано: {len(parts) - len(takes)})")

# 2. окна кандидатов на сетке кадров
def window_start(ps):
    lo = ps - PAD - WIN; hi = ps - PAD
    prev = last_speech(lo - 0.3, lo)                        # не заходить в предыдущую речь
    if prev is not None: lo = max(lo, prev + 0.02)
    lo = min(lo, hi)
    return sorted({fr(t) for t in np.arange(lo, hi + 1e-6, 1 / FPS)})
def window_end(pe):
    lo = pe + PAD; hi = min(pe + PAD + WIN, SRC_DUR - 0.1)
    nxt = first_speech(hi, hi + 0.3)
    if nxt is not None: hi = min(hi, nxt - 0.03)
    hi = max(hi, lo)
    return sorted({fr(t) for t in np.arange(lo, hi + 1e-6, 1 / FPS)})
cand_s = [window_start(p[1]) for p in parts]; cand_e = [window_end(p[2]) for p in parts]

cache = {}
def desc(t):
    k = round(t * FPS)
    if k not in cache:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{k / FPS:.4f}", "-i", SRC, "-frames:v", "1",
                            "-vf", "crop=480:520:120:240,scale=96:104,format=gray", "-f", "rawvideo", "-"], capture_output=True)
        cache[k] = np.frombuffer(r.stdout, dtype=np.uint8).astype(float) if len(r.stdout) == 96 * 104 else None
    return cache[k]

# 3. стык A->B
start = [None] * len(parts); end = [None] * len(parts); start[0] = cand_s[0][-1]
for j in range(len(parts)):
    ce = cand_e[j]
    if j + 1 == len(parts): end[j] = ce[0]; continue
    cs = cand_s[j + 1]; best = None
    for e in ce:
        da = desc(e - 1 / FPS)
        for s in cs:
            db = desc(s)
            if da is None or db is None: continue
            c = np.abs(da - db).mean() + LAMBDA * ((e - ce[0]) + (cs[-1] - s))
            if best is None or c < best[0]: best = (c, e, s)
    if best is None: end[j], start[j + 1] = ce[0], cs[-1]
    else:
        end[j], start[j + 1] = best[1], best[2]
        same = parts[j][0] == parts[j + 1][0]
        print(f"стык {j:2d} {'(пауза внутри тейка)' if same else '(смена тейка)      '}: разница кадров {np.abs(desc(best[1]-1/FPS)-desc(best[2])).mean():5.1f}")

# 4. план на новой шкале
segs, out_words, tl = [], [], 0.0
for j, (tid, ps, pe, wi) in enumerate(parts):
    s, e = start[j], end[j]
    n = max(1, round((e - s) * FPS)); d = n / FPS
    segs.append({"take": tid, "src0": round(s, 4), "dur": round(d, 4), "t0": round(tl, 4), "inner": j > 0 and parts[j - 1][0] == tid})
    for i in wi:
        txt = clean(W[i][2])
        if filler(txt): continue
        t0 = min(max(W[i][0], s), s + d)
        out_words.append({"t": round(t0 - s + tl, 3), "e": round(min(W[i][1], s + d) - s + tl, 3), "w": FIX.get(txt, txt), "take": tid})
    tl += d
json.dump({"total": round(tl, 4), "segs": segs, "words": out_words}, open(OUT, "w"), ensure_ascii=False, indent=1)
print(f"итого {tl:.2f} с, кусков {len(segs)}, слов {len(out_words)}")
