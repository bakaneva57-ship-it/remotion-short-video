"""Чистовая нарезка говорящего: вырезаем «э-э», «и-и-и», оговорки, повторы (оставляем ПОСЛЕДНИЙ вариант) и паузы.

    .venv/bin/python -I scripts/make_vlad_cut.py data/vlad-full.json public/vlad1.mp4 public/vlad-ultra/final-cut.mp4 public/vlad-ultra/final-cuts.json

REMOVE: индексы слов расшифровки (data/vlad-full.json), которые убираем целиком. Всё решается по словам,
звук и картинка режутся вместе. Правило пользователя 26.10.2026: повторы убираем, берём последнюю версию;
паузы и неуверенность вырезаем.
"""
import json, subprocess, sys
import numpy as np

words = json.load(open(sys.argv[1]))
# GigaAM «опережает» речь на ~0.1 с (проверено по огибающей звука: «2 000», «прочим», «Это»); сдвигаем все времена
SHIFT_MS = 0  # в чистовой версии не нужен: границы выравниваются по тишине (snap)
src, dst, cuts_json = sys.argv[2], sys.argv[3], sys.argv[4]
REMOVE = {
    0, 1, 2,          # «Пошла?», «Так, ну»
    40,               # э-э-э
    95,               # и-и-и
    101, 102, 103, 104, 105, 106,  # первая, оборванная версия «около четырёхсот человек написали комментарии в»
    125,              # «Ну,»
    137, 177,         # и-и-и
    204,              # А-а
    240, 241,         # «А, подожди.»
    242,              # первое «Нас» (дубль)
}
REMOVE |= set(range(249, 264))  # хвост «2 000. Это собралось за 30 дней…» собираем вручную (MANUAL_TAIL)
# по огибающей звука: тишина 119.71–119.75 (после «2 000»), 120.32–120.38, 120.99–121.08, 124.04+
MANUAL_TAIL = [[119.73, 120.35],   # «Это собралось»
               [121.04, 124.00]]   # «за 30 дней, и сейчас мы разгоняемся. Всё.» (первое «за 30 дней» убрано: берём последний вариант)
START_LOCK = {205: 97.64}          # «А-а ссылка…»: «А-а» и «ссылка» слитно, режем по звуку
GAP_JOIN = 0.40       # пауза внутри фразы длиннее этого вырезается
# Время слов из расшифровки неточное (до 0.5 с): границы разрезов выравниваем по реальной тишине.
_raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", src, "-vn", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
_a = np.frombuffer(_raw, np.float32)
_W = 160  # 10 мс
ENV = np.array([20 * np.log10(np.sqrt(np.mean(_a[i:i + _W] ** 2)) + 1e-9) for i in range(0, len(_a) - _W, _W)])
_SIL = ENV < -34
def snap(t, reach=0.30, minrun=3):
    """Ближайший к t настоящий промежуток тишины (не короче 30 мс); если рядом тишины нет, t остаётся как есть."""
    lo, hi = max(0, int((t - reach) * 100)), min(len(ENV) - 2, int((t + reach) * 100))
    best, bd = None, 1e9
    i = lo
    while i <= hi:
        if _SIL[i]:
            j = i
            while j + 1 < len(_SIL) and _SIL[j + 1]: j += 1
            if j - i + 1 >= minrun:
                c = (i + j) / 2 / 100 + 0.005
                if abs(c - t) < bd: best, bd = c, abs(c - t)
            i = j + 1
        else:
            i += 1
    return best if best is not None else t
keep = [i for i in range(len(words)) if i not in REMOVE]
segs = []             # [старт, конец] в исходном видео
cur = None
for k, i in enumerate(keep):
    s, e = words[i]["startMs"] / 1000, words[i]["endMs"] / 1000
    prev = keep[k - 1] if k else None
    brk = cur is None
    if prev is not None:
        gap = s - words[prev]["endMs"] / 1000
        if prev + 1 != i or gap > GAP_JOIN:  # между словами что-то вырезано или большая пауза
            brk = True
    if brk:
        if cur: segs.append(cur)
        locked = i in START_LOCK
        po = words[i - 1]["endMs"] / 1000 if i else 0.0   # конец предыдущего слова ИСХОДНИКА (в т.ч. вырезанного)
        cur = [START_LOCK[i] if i in START_LOCK else max(0, s - min(0.06, max(0.0, s - po - 0.015))), e, i, i]
    else:
        cur[1] = e; cur[3] = i
    if k + 1 < len(keep):
        nxt = words[keep[k + 1]]["startMs"] / 1000
        endpad = 0.18 if words[i]["text"].strip()[-1:] in ".?!" else 0.10
        no = words[i + 1]["startMs"] / 1000   # начало следующего слова ИСХОДНИКА: не залезать в вырезанное слово
        cur[1] = e + min(endpad, max(0.0, (no - e) - 0.02)) if keep[k + 1] != i + 1 else min(e + endpad, (e + nxt) / 2 if nxt - e < 2 * endpad else e + endpad)
    else:
        cur[1] = e + 0.30
if cur: segs.append(cur)
# склеить встык сегменты, которые стали соприкасаться
merged = []
for a, b, fi, li in segs:
    if merged and a <= merged[-1][1] + 0.02:
        merged[-1][1] = max(merged[-1][1], b); merged[-1][3] = li
    else:
        merged.append([a, b, fi, li])
LOCKED_STARTS = set(START_LOCK.values())
def _start(a, fi):
    if a in LOCKED_STARTS: return a
    t = snap(a)
    po = words[fi - 1]["endMs"] / 1000 if fi else 0.0
    return min(max(t, po - 0.10), words[fi]["startMs"] / 1000 + 0.12)   # не уходить в соседнее (вырезанное) слово
def _end(b, li):
    t = snap(b)
    hi = words[li + 1]["startMs"] / 1000 + 0.08 if li + 1 < len(words) else 1e9
    return max(min(t, hi), words[li]["endMs"] / 1000 - 0.15)
segs = [[_start(a, fi), _end(b, li)] for a, b, fi, li in merged] + [list(x) for x in MANUAL_TAIL]
segs = [x for x in segs if x[1] - x[0] > 0.25]
fc, inputs = [], ""
for n, (a, b) in enumerate(segs):
    fc.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{n}]")
    d = b - a
    fc.append(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.02:.3f}:d=0.02[a{n}]")
    inputs += f"[v{n}][a{n}]"
fc.append(f"{inputs}concat=n={len(segs)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-r", "30", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "30", "-c:a", "aac", "-b:a", "192k", dst], check=True)
t, marks = 0.0, []
for a, b in segs:
    marks.append(round(t, 3)); t += b - a
json.dump({"duration": round(t, 3), "cuts": marks[1:], "segments": [[round(a, 3), round(b, 3)] for a, b in segs]}, open(cuts_json, "w"))
print(f"сегментов {len(segs)}, итоговая длина {t:.1f} с (было {words[-1]['endMs']/1000:.1f} с)")
