#!/usr/bin/env python3
"""Сборка нарезки в стиле «ЭТОТ» из Студии: база (слайд сверху, спикер снизу, без пауз) + слова GigaAM + вставки + субтитры → рендер Remotion.
Использование: python3 tools/etot_build.py <источник> <№> <от_с> <до_с> [--plan-only]
Параметры монтажа: projects/dadaria-reels/media/clip-inserts/<источник>/<№>/montage.json (правятся в Студии, «Нарезка»).
Ход: тот же каталог, status.json {state, text, pct}."""
import argparse
import difflib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import zlib
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
OUT = Path.home() / "Movies" / "Ролики" / "ЧЕРНОВИКИ" / "нарезка"
REM = HOME / "engine" / "remotion"
FIX = {"человека.": "человеков.", "прихожаним,": "прихожанин,", "ночну": "начну", "бог?": "Бог?", "христос": "Христос", "есть": "если", "нечастивых": "нечестивых", "переведёт": "перейдёт", "правидных.": "праведных.", "Руки": "В руки", "потерял?": "потерял", "noу": "no", "Ноумен,": "No man,", "Ноумен": "No man", "вайп,": "вайб,", "вайп": "вайб", "анти-граaviти.": "антигравити.", "мegamosг,": "мозг,"}

def accept_render(candidate: Path, target: Path) -> None:
    """Expose only a checked candidate; preserve the prior render before replacement."""
    sys.path.insert(0, str(HOME / "engine"))
    from factory.audio_channels import gate
    gate(candidate, "готовый ЭТОТ после музыки и повторного рендера")
    # 24.11 её правило: голос −14 LUFS (нормализация всего микса после рендера)
    normed = candidate.with_name(candidate.stem + "-lufs.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(candidate),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",  # 26.11: loudnorm уводит звук в 96/192 кГц → дрейф голоса от губ/субтитров
                   
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(normed)], check=True)
    candidate.unlink()
    normed.rename(candidate)
    if target.exists():
        backup = target.parent / "old-audio-checked"
        backup.mkdir(exist_ok=True)
        shutil.copy2(target, backup / f"{target.stem}-{time.time_ns()}{target.suffix}")
    os.replace(candidate, target)

HOME_STYLE = Path(__file__).resolve().parent.parent / "knowledge/styles/defaults"
DEFAULTS = {"small_size": 40, "big_scale": 0.8, "red_share": 0.25, "min_gap": 1.5, "min_base": 2.0, "music": None, "sfx": None, "no_lists": False, "max_words": 3, "red_one": True, "inserts": {}, "title": None, "outro": None, "outro_cover": None, "ins_extra": [], "layout": None, "speaker_x": 880, "split_x": [293, 880], "capY": None, "cap_back": None, "source": None, "cap_mode": None, "stickers": [], "title_style": None, "title_sub": None, "title_size": None, "title_to": None, "cap_x": None, "word_smear": False, "word_pop": False, "zooms": [], "cap_font": None, "sticker_sync": False, "accents": [], "acc_top": None, "auto_accents": False, "auto_zooms": False, "text_style": None}  # music: {"src": "assets/music/….mp3", "volume": 0.07} — под вайб, негромко; auto_accents/auto_zooms: 24.11 её правило для dadaria-reels

# перечисления: порядковые слова → номер пункта
ORD = {1: ("во-первых", "первое", "первый", "первая", "первым"), 2: ("во-вторых", "второе", "второй", "вторая", "вторым"),
       3: ("в-третьих", "третье", "третий", "третья", "третьим"), 4: ("в-четвёртых", "в-четвертых", "четвёртое", "четвертое", "четвёртый", "четвертый"),
       5: ("в-пятых", "пятое", "пятый"), 6: ("в-шестых", "шестое", "шестой"), 7: ("в-седьмых", "седьмое", "седьмой")}
ORD_ANY = {w.replace("ё", "е"): n for n, ws in ORD.items() for w in ws}  # «во-первых» и т. п. — всегда маркер; прилагательные — только в начале фразы
ORD_ALWAYS = {w for w in ORD_ANY if w.startswith("в")}
STOP = {"когда", "что", "чтобы", "если", "где", "кто", "как", "потому", "который", "которая", "которое", "которые", "но", "а", "значит",
        "ну", "вот", "да", "нет", "то", "это", "или", "и", "так", "тогда", "хотя", "пока", "ведь", "же"}


SACRED = {"бог", "бога", "богу", "богом", "боге", "боже", "господь", "господа", "господу", "господом", "господи", "христос", "христа", "христу", "христом", "иисус", "иисуса", "иисусу", "иисусом"}


def sacred(t: str) -> str:
    """Бог/Господь/Христос с заглавной (правило пастора, 13.11): GigaAM пишет их строчными."""
    m = re.match(r"^([«\"(]*)([^\W\d_]+)(.*)$", t)
    return m[1] + m[2].capitalize() + m[3] if m and m[2].lower() in SACRED and m[2][0].islower() else t


def norm(t: str) -> str:
    return re.sub(r"[^\w\-]", "", t.lower()).replace("ё", "е") if t else ""


def detect_lists(words: list) -> list:
    """Ищет перечисления в словах [(текст, начало, конец)]. Возвращает списки пунктов: [[(i_первого, i_последнего), ...], ...]."""
    nw = len(words)
    starts_phrase = lambda i: i == 0 or bool(re.search(r"[.,?!:;]$", words[i - 1][0])) or words[i][1] - words[i - 1][2] > 0.3
    sent_end = lambda i: bool(re.search(r"[.?!]$", words[i][0]))
    out = []
    # 1) порядковые: во-первых / первое / 1 … подряд 1, 2, 3 (не дальше 25 с друг от друга)
    marks = []
    for i, (t, _, _) in enumerate(words):
        w = norm(t)
        n = ORD_ANY.get(w)
        if n is None and re.fullmatch(r"\d", w) and starts_phrase(i) and re.search(r"[.):]$", t.strip()):
            n = int(w)  # «1. …», «2) …»
        if n and (w in ORD_ALWAYS or starts_phrase(i) or t.strip()[:1].isupper() or (i + 1 < nw and words[i + 1][0].strip() in ("—", "-", "–"))):  # 25.11: «Первое — это…» без паузы перед словом (s24-10) тоже маркер: заглавная или тире следом
            marks.append((i, n))
    chain = []
    for i, n in marks + [(nw, -1)]:
        # 25.11: случайное «первый» (первый раз) не рвёт начатую цепочку «во-первых → во-вторых»; «во-…» держит цепочку до 80 с (s24-09)
        if n == 1 and len(chain) == 1 and i < nw and norm(words[i][0]) not in ORD_ALWAYS:
            continue
        strong = i < nw and norm(words[i][0]) in ORD_ALWAYS
        if chain and n == chain[-1][1] + 1 and words[i][1] - words[chain[-1][0]][1] <= (80 if strong else 40):
            chain.append((i, n))
            continue
        if len(chain) >= 2:
            items = [(s, chain[k + 1][0] - 1) for k, (s, _) in enumerate(chain[:-1])]
            last = chain[-1][0]
            e = last
            while e + 1 < nw and (e == last or not sent_end(e)) and words[e + 1][1] - words[last][1] <= 8:
                e += 1
            out.append(items + [(last, e)])
        chain = [(i, n)] if n == 1 else []
    # 2) серия через запятую с «и/или» в конце: «молиться, поститься, служить и читать»
    used = {k for lst in out for s, e in lst for k in range(s, e + 1)}
    sent_starts = [0] + [i + 1 for i in range(nw - 1) if sent_end(i)]
    for si, s0 in enumerate(sent_starts):
        s1 = (sent_starts[si + 1] if si + 1 < len(sent_starts) else nw) - 1
        parts, cur = [], []
        for i in range(s0, s1 + 1):
            cur.append(i)
            if re.search(r"[,;:]$", words[i][0]) or i == s1:
                parts.append(cur)
                cur = []
        for p, part in enumerate(parts):
            conj = [k for k, i in enumerate(part) if k > 0 and norm(words[i][0]) in ("и", "или")]
            if not conj:
                continue
            a, b = part[:conj[0]], part[conj[0]:]
            if not (1 <= len(a) <= 3 and 2 <= len(b) <= 4):
                continue
            prev = []
            for q in range(p - 1, -1, -1):
                pq = parts[q]
                if len(pq) > 3 or norm(words[pq[0]][0]) in STOP:
                    break
                prev.insert(0, pq)
            if not prev or norm(words[a[0]][0]) in STOP:
                continue
            items = [(x[0], x[-1]) for x in prev + [a, b]]
            if not any(k in used for s, e in items for k in range(s, e + 1)):
                out.append(items)
    return sorted(out, key=lambda lst: lst[0][0])


def list_label(words: list, s: int, e: int, n: int = 4) -> str:
    """Подпись пункта: слова без маркера «во-первых»/«и», до n слов, без знаков в конце."""
    ws = [words[k][0] for k in range(s, e + 1)]
    while ws and (norm(ws[0]) in ORD_ANY or norm(ws[0]) in ("и", "или") or re.fullmatch(r"\d[.):]?", ws[0].strip())):
        ws = ws[1:]
    return re.sub(r"[.,?!:;]$", "", " ".join(ws[:n]))


def snap_inserts(ins: list, caps: list) -> list:
    """Границы вставки не режут подпись (её правка 9.11 к №1): подпись на стыке вставки целиком уходит на вставку или целиком с неё."""
    for x in ins:
        for c in caps:
            if c["from"] < x["from"] < c["to"]:
                x["from"] = round(c["from"], 2) if x["from"] - c["from"] <= 0.6 else round(c["to"], 2)
                break
        x["to"] = round(max(x["to"], min(x["from"] + 3.0, x["from"] + x["max"])), 2)  # 12.11: после сдвига начала — не короче 3 с
        for c in caps:
            if c["from"] < x["to"] < c["to"]:
                if c["to"] - x["to"] <= 0.9 and c["to"] - x["from"] <= x["max"]:
                    x["to"] = round(c["to"], 2)
                elif c["from"] - x["from"] < 3.0:  # 12.11 её правило «вставка 3–5 с» важнее стыка по подписи
                    x["to"] = round(min(c["to"], x["from"] + x["max"]), 2)
                else:
                    x["to"] = round(c["from"], 2)
                break
        x["len"] = round(x["to"] - x["from"], 2)
    return ins


def schedule_inserts(ins: list, dur: float, min_gap: float = 1.5, min_base: float = 2.0, first: float = 2.0) -> list:
    """Раскладка вставок без «мигания» базы: [{from, len, max}] → + to.
    Первая не раньше first; базы между вставками меньше min_gap — стыкуем встык (общая граница); от min_gap до min_base —
    сдвигаем следующую так, чтобы база шла min_base; хвост базы в конце меньше min_gap — тянем последнюю до конца."""
    out = []
    for x in sorted(ins, key=lambda x: x["from"]):
        x = dict(x)
        x["from"] = round(max(x["from"], first), 2)
        x["to"] = round(min(x["from"] + x["len"], dur), 2)
        if out:
            p = out[-1]
            gap = x["from"] - p["to"]
            if gap < min_gap:  # встык
                if gap < 0:  # перекрытие: режем предыдущую, но не короче 1,5 с
                    x["from"] = round(max(x["from"], p["from"] + 1.5), 2)
                    p["to"] = x["from"]
                else:  # дырка: тянем предыдущую, сколько даёт её исходник, остаток — следующая начинается раньше
                    p["to"] = round(min(x["from"], p["from"] + p["max"]), 2)
                    x["from"] = p["to"]
                x["to"] = round(min(max(x["to"], x["from"] + 1.5), x["from"] + x["max"], dur), 2)
            elif gap < min_base:  # база слишком короткая — сдвигаем вставку позже
                x["from"] = round(p["to"] + min_base, 2)
                x["to"] = round(min(x["from"] + x["len"], dur), 2)
        if dur - x["from"] < 1.0:  # места нет — вставку не ставим
            continue
        out.append(x)
    if out and 0 < dur - out[-1]["to"] < min_gap:
        out[-1]["to"] = round(min(dur, out[-1]["from"] + out[-1]["max"]), 2)
    return out


def rejected_insert_files(items):
    """«Своя» убирает старый кандидат; реализованную собственную задумку сохраняем."""
    drop = set()
    for item in items:
        file = item.get("file")
        if not file:
            continue
        verdict = item.get("verdict")
        applied = bool(item.get("own")) and item.get("applied_own") == item.get("own")
        if verdict == "no" or (verdict == "own" and not applied):
            drop.add(file)
        elif verdict == "own" and item.get("approved_preview") != file and item.get("approved_preview"):
            drop.add(item["approved_preview"])
    return drop


def layout_filter(layout, sx, split_x):
    """Раскладка базы 9:16 (1080×1920) из горизонтального кадра 1280×720. None — как у пастора (слайд сверху, спикер снизу);
    solo — крупно один говорящий (центр sx); split — двое друг над другом (центры split_x); full — весь кадр по центру на размытом фоне."""
    clamp = lambda v, lo, hi: int(max(lo, min(hi, v)))
    if layout == "solo":
        return f"[0:v]crop=405:720:{clamp(sx - 202, 0, 875)}:0,scale=1080:1920:flags=lanczos"
    if layout == "split":
        a, b = (clamp(x - 405, 0, 470) for x in split_x)
        return f"[0:v]split[a][b];[a]crop=810:720:{a}:0,scale=1080:960:flags=lanczos[t];[b]crop=810:720:{b}:0,scale=1080:960:flags=lanczos[u];[t][u]vstack"
    if layout == "wide":
        return "[0:v]null"
    if layout == "vertical":  # своё видео с телефона 9:16 как есть, без обработки цвета (стиль «Подкастный», 11.11)
        return "[0:v]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,fps=30"
    if layout == "full":
        return "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2"
    return "[0:v]split[a][b];[a]crop=665:377:590:53,scale=1080:608:flags=lanczos[top];[b]crop=590:720:0:0,scale=1080:1312:flags=lanczos[bot];[top][bot]vstack"


def heal_black(base: Path) -> list:
    """Провал в чёрное в самом исходнике (камера моргнула, 13.11 нарезка 5 жены пастора, 3–7 кадров): кадры заменяются последним целым (freezeframes), звук не трогаем."""
    bl = black_frames(base)
    if not bl:
        return []
    # 13.11 нарезка 8: исходник 29,97 к/с — номер кадра по 30 промахивался на 3 кадра
    rr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", str(base)], capture_output=True, text=True).stdout.strip().split("/")
    fps = float(rr[0]) / float(rr[1]) if len(rr) == 2 and float(rr[1]) else 30.0
    fr = sorted({int(t * fps + 0.001) for t in bl})
    runs, cur = [], [fr[0]]
    for k in fr[1:]:
        if k - cur[-1] <= 2:
            cur.append(k)
        else:
            runs.append(cur)
            cur = [k]
    runs.append(cur)
    runs = [r for r in runs if r[0] > 4]
    if not runs:
        return []
    for r in runs:
        tmp = base.with_name(base.stem + "-heal.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", str(base), "-i", str(base), "-filter_complex", f"[0:v][1:v]freezeframes=first={r[0] - 2}:last={r[-1] + 2}:replace={r[0] - 4}[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "copy", "-movflags", "+faststart", str(tmp)])
        tmp.replace(base)
    return bl


def black_frames(f: Path) -> list:
    """Секунды почти чёрных кадров готового ролика (ffmpeg blackframe)."""
    r = subprocess.run(["ffmpeg", "-i", str(f), "-vf", "blackframe=amount=90", "-an", "-f", "null", "-"], capture_output=True, text=True)
    out = [float(m) for m in re.findall(r"blackframe.* t:([0-9.]+)", r.stderr)]
    # 13.11 нарезка 8: почти чёрный кадр исходника blackframe пропускал → ещё blackdetect (порог яркости 0,1)
    r2 = subprocess.run(["ffmpeg", "-i", str(f), "-vf", "blackdetect=d=0.01:pix_th=0.1", "-an", "-f", "null", "-"], capture_output=True, text=True)
    for a0, a1 in re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", r2.stderr):
        t = float(a0)
        while t < float(a1) - 0.001:
            out.append(round(t, 3)); t += 1 / 30
    return sorted(set(out))


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


FPS = 30  # Etot-Clip рендерит 30 к/с (fps=30 в подготовке)


def splice(old: Path, piece: Path, t0: float, out: Path) -> None:
    """Готовый ролик до t0 + новый кусок + готовый ролик после куска (27.11, правка без полного рендера)."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(piece)], capture_output=True, text=True).stdout)
    t1 = t0 + dur
    fc = (f"[0:v]trim=0:{t0},setpts=PTS-STARTPTS[a];[0:a]atrim=0:{t0},asetpts=PTS-STARTPTS[aa];"
          f"[0:v]trim=start={t1},setpts=PTS-STARTPTS[c];[0:a]atrim=start={t1},asetpts=PTS-STARTPTS[ca];"
          f"[a][aa][1:v][1:a][c][ca]concat=n=3:v=1:a=1[v][au]")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(old), "-i", str(piece), "-filter_complex", fc, "-map", "[v]", "-map", "[au]",
         "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "aac", "-movflags", "+faststart", str(out)])
    piece.unlink(missing_ok=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("n", type=int)
    ap.add_argument("t_from", type=float)
    ap.add_argument("t_to", type=float)
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--unapproved", action="store_true", help="ночь: собрать без её ответов по вставкам, с меткой «не согласовано»")
    a = ap.parse_args()
    d = HOME / "projects/dadaria-reels/media/clip-inserts" / a.src / f"{a.n:02d}"
    d.mkdir(parents=True, exist_ok=True)
    status = d / "status.json"
    # ловушка 13.11: два рендера одного ролика (чат + «Пересобрать» в Студии) делят порт и файл → падает один
    me = f"etot_build.py {a.src} {a.n} "
    others = [ln for ln in subprocess.run(["pgrep", "-fl", "etot_build.py"], capture_output=True, text=True).stdout.splitlines()
              if me in ln and not ln.startswith(f"{os.getpid()} ")]
    if others and not a.plan_only:
        sys.exit(f"уже идёт сборка {a.src} {a.n} — дождитесь её")

    def st(state: str, text: str, pct: int = 0) -> None:
        status.write_text(json.dumps({"state": state, "text": text, "pct": pct}, ensure_ascii=False), encoding="utf-8")

    try:
        st("run", "база и слова", 5)
        OUT.mkdir(parents=True, exist_ok=True)
        nn = f"{a.n:02d}"
        HQ = bool(os.environ.get("ETOT_HQ"))  # 13.11: источник video-hq.mp4 (1080p), имена с «HQ»
        tag = "" if a.src.lower() == "dmqlbk4awmg" else a.src.lower() + "-" + ("HQ-" if HQ else "")  # у пастора имена без источника (так было), у остальных с ним, чтобы № не путались
        mf = d / "montage.json"
        par0 = json.loads(mf.read_text(encoding="utf-8")) if mf.is_file() else {}
        base = OUT / f"нарезка-{tag}{nn}-вариант-Б-без-пауз.mp4"
        if not base.is_file():
            # свой исходник (montage.json "source", путь от дома) или скачанный с YouTube
            video = HOME / par0["source"] if par0.get("source") else next((HOME / "library/refs/youtube").glob(f"*/*{a.src.lower()}*/{'video-hq.mp4' if HQ else 'video.mp4'}"))
            raw = OUT / f"нарезка-{tag}{nn}-вариант-Б-слайд-сверху.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.t_from), "-t", str(a.t_to - a.t_from), "-i", str(video), "-filter_complex",
                 layout_filter("wide" if par0.get("layout") == "mix" else par0.get("layout"), par0.get("speaker_x", 880), par0.get("split_x", [293, 880])),
                 "-c:v", "libx264", "-crf", "16" if HQ else "20", "-preset", "fast", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(raw)])
            # Проверяем ровно вырезанный голосовой сегмент, не первые60секунд длинного источника.
            sys.path.insert(0, str(HOME / "engine"))
            from factory.audio_channels import analyze as _audio_analyze, fix as _audio_fix, gate as _audio_gate
            _voice_report = _audio_analyze(raw)
            if _voice_report["verdict"] == "fixable":
                import time as _audio_time
                _stamp = str(_audio_time.time_ns())
                _fixed = raw.with_name(raw.stem + ".audio-fixed-" + _stamp + raw.suffix)
                _audio_fix(raw, _fixed)
                _original = raw.with_name(raw.stem + ".before-audio-fix-" + _stamp + raw.suffix)
                raw.rename(_original)  # сохраняем исходный звук, не удаляем
                _fixed.rename(raw)
            _audio_gate(raw, "исходный сегмент голоса")
            if par0.get("layout") == "mix":  # широкий кадр без пауз → микс планов (tools/mix_layout.py)
                wide = OUT / f"нарезка-{tag}{nn}-широкий-без-пауз.mp4"
                run([sys.executable, str(HOME / "tools/cut_pauses.py"), str(raw), str(wide)])
                run([str(REM / ".venv/bin/python"), str(HOME / "tools/mix_layout.py"), str(wide), str(base), "--json", str(d / "mix.json")])
            elif par0.get("source"):
                # Свой исходник (разговорный ролик): паузы режем все, на стыках дублей — до щелчка петлички впритык.
                # Правило на все монтажи, её слова 14.11: «одно и то же приходится повторять сотни раз» (12.11, 13.11, 14.11).
                # cut_pauses брал только тишину > 1,8 с, щелчок её ломал — стыки оставались. Слова сырого файла нужны, чтобы не срезать тихие.
                raw_words, joins_f = d / "words.raw.json", d / "joins.json"
                run([str(REM / ".venv/bin/python"), str(REM / "scripts/gigaam_transcribe.py"), str(raw), str(raw_words)], cwd=REM)
                run([str(REM / ".venv/bin/python"), "-I", str(REM / "scripts/tighten_pauses.py"), str(raw), str(base), str(d / "tight.json"),
                     "--words", str(raw_words), *(["--joins", str(joins_f)] if joins_f.is_file() and a.t_from == 0 else [])])
            else:
                run([sys.executable, str(HOME / "tools/cut_pauses.py"), str(raw), str(base)])
        sys.path.insert(0, str(HOME / "engine"))
        from factory.audio_channels import gate as _audio_gate
        _audio_gate(base, "основа клипа до музыки (при дефекте пересобрать source/base)")
        heal_black(base)
        # 24.11 её «жёсткий проёб»: съеденные слова (обрезки посреди фразы, пропавший призыв в конце). Сверка исходник ↔ база;
        # пропало хоть одно слово, не помеченное в edl.json "repeats", — сборка останавливается, черновик не уходит ей.
        if (d / "words.raw.json").is_file() and not os.environ.get("ETOT_SKIP_SPEECH_CHECK"):
            r = subprocess.run([str(REM / ".venv/bin/python"), str(HOME / "tools/speech_diff_check.py"), str(d), str(base)], capture_output=True, text=True)
            print(r.stdout)
            if r.returncode:
                sys.exit("СТОП: в базе съедена речь (см. выше). Верни слова в edl.json или пометь настоящие дубли в \"repeats\" и пересобери.")
        words_f = d / "words.json"
        if not words_f.is_file():
            run([str(REM / ".venv/bin/python"), str(REM / "scripts/gigaam_transcribe.py"), str(base), str(words_f)], cwd=REM)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(base)],
                                   capture_output=True, text=True, check=True).stdout)
        # стиль аккаунта по умолчанию (23.11): для dadaria-reels — ЮДЖИСИ из последнего одобренного, а не красный «ЭТОТ»
        acc = HOME_STYLE / "dadaria-reels.json" if "dadaria-reels" in str(d) else None
        acc_d = {k: v for k, v in json.loads(acc.read_text(encoding="utf-8")).items() if k in DEFAULTS} if acc and acc.is_file() else {}
        par = {**DEFAULTS, **acc_d, **(json.loads((d / "montage.json").read_text(encoding="utf-8")) if (d / "montage.json").is_file() else {})}
        if acc_d and par.get("title_style") != acc_d.get("title_style"):
            sys.exit(f"СТОП: стиль заголовка {par.get('title_style')!r} ≠ стиль аккаунта {acc_d.get('title_style')!r} ({acc}). Чтобы сменить стиль — её слово + правка файла стиля.")
        for sk in par.get("stickers", []):
            sk["w"] = max(sk.get("w", 0), 0.37)  # мемы не крошечные: не уже 37 % (~400 px) кадра (её правило, 23.11)
        words = []
        edited_f = d / "words.edited.json"  # её правки текста распознавания из Студии (таймкоды те же)
        edited = json.loads(edited_f.read_text(encoding="utf-8")) if edited_f.is_file() else None
        for i, x in enumerate(json.loads(words_f.read_text(encoding="utf-8"))):
            t = x["text"].strip()
            t = sacred(edited[i]) if edited and i < len(edited) else sacred(FIX.get(t, t))  # заглавные Бог/Господь и в её правленых словах (13.11)
            if not t:  # слово убрано её правкой текста (склейка двух слов в одно)
                continue
            words.append((t, x["startMs"] / 1000, x["endMs"] / 1000))
        # перечисления: пункт → номер; на границах пунктов фразы рвутся принудительно
        lists_w = [] if par.get("no_lists") else detect_lists(words)
        item_of, cut = {}, set()  # индекс слова → (№ списка, № пункта)
        for li, lst in enumerate(lists_w):
            for n, (s, e) in enumerate(lst, 1):
                cut |= {s, e + 1}
                for k in range(s, e + 1):
                    item_of[k] = (li, n)
        # фразы: до 4 слов, рвём по знакам и паузам
        chunks, cur, cidx = [], [], []
        for i, w in enumerate(words):
            if cur and (i in cut or re.match(r"^[«\"(\[]", w[0])):  # цитата/скобки — всегда с новой строки (её правка 10.11)
                chunks.append(cur)
                cur = []
            if not cur:
                cidx.append(i)
            cur.append(w)
            gap = (words[i + 1][1] - w[2]) if i + 1 < len(words) else 9
            tiny = len(re.sub(r"\W", "", w[0])) <= 2 and not re.search(r"[.,?!]$", w[0])  # слово из 1–2 букв не заканчивает подпись (её правка 9.11: «слова по одной букве не стоят»)
            end_sent = re.search(r"[.?!…][»\"”)]*$", w[0])  # конец предложения закрывает подпись всегда, даже из одного слова (её правка 9.11: «придут обстоятельства» не склеивать с прошлой фразой)
            if end_sent or (re.search(r"[,][»\"”)]*$", w[0]) and len(cur) >= 2) or (len(cur) >= par["max_words"] and not tiny) or gap > 0.5:
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        in_list = [item_of.get(cidx[i]) for i in range(len(chunks))]
        score = [max(len(re.sub(r"\W", "", t)) for t, _, _ in c) + (6 if any(re.search(r"\d", t) for t, _, _ in c) else 0) + (2 if len(c) >= 2 else 0)
                 for c in chunks]
        keys, k = set(), max(1, round(par["red_share"] * len(chunks)))
        for i in sorted(range(len(chunks)), key=lambda i: -score[i]):
            if len(keys) >= k:
                break
            if i - 1 not in keys and i + 1 not in keys and not in_list[i]:
                keys.add(i)
        caps = []
        for i, c in enumerate(chunks):
            txt = [t for t, _, _ in c if t.strip()] or [""]  # слово, удалённое ею в Студии (""), не даёт двойной пробел
            nxt = chunks[i + 1][0][1] if i + 1 < len(chunks) else c[-1][2] + 0.3
            row = {"from": round(c[0][1], 2), "to": round(min(nxt, c[-1][2] + 0.45), 2)}
            if in_list[i]:
                li, n = in_list[i]
                s = cidx[i]
                lab = list_label(words, s, s + len(c) - 1, 6) if s == lists_w[li][n - 1][0] else re.sub(r"[.,?!:;]$", "", " ".join(txt))
                row |= {"key": False, "small": "", "big": lab, "mode": "list", "list": li, "item": n}
            elif i in keys and len(txt) >= 2:
                sm = len(txt) - 1 if par["red_one"] else (1 if len(txt) <= 3 else 2)  # red_one: красным одно слово (её правка к №12)
                row |= {"key": True, "small": re.sub(r"[.,]$", "", " ".join(txt[:sm])), "big": re.sub(r"[.,]$", "", " ".join(txt[sm:]))}
            else:
                row |= {"key": False, "small": "", "big": re.sub(r"[.,]$", "", " ".join(txt))}
            caps.append(row)
        lists = []
        for lst in lists_w:
            e = lst[-1][1]
            nxt = words[e + 1][1] if e + 1 < len(words) else words[e][2] + 0.45
            lists.append({"from": round(words[lst[0][0]][1], 2), "to": round(max(words[e][2], min(nxt, words[e][2] + 0.45)), 2),
                          "items": [{"n": n, "from": round(words[s][1], 2), "label": list_label(words, s, ee)} for n, (s, ee) in enumerate(lst, 1)]})
        # вставки: загруженные файлы -> фразы по имени файла (имя Magnific = начало промпта)
        ins_json = HOME / "knowledge/clips" / f"inserts-{a.src}.json"
        cand = []
        for jf in (ins_json, HOME / "knowledge/clips" / f"inserts-v5-{a.src}.json"):  # v5: промпты 10.11 (необычные ракурсы)
            if jf.is_file():
                cand += [i for i in json.loads(jf.read_text(encoding="utf-8")).get("inserts", []) if i["n"] == a.n]
        letters = lambda s: re.sub(r"[^a-z]", "", s.lower())
        ins = []
        pairs = []
        for f in sorted(p for p in d.iterdir() if p.suffix.lower() in (".mp4", ".mov", ".webm")):
            fl = letters(f.stem).removeprefix("magnific")
            keys = {fl[:28], fl.removeprefix("s")[:28]}  # имя файла может идти с «01-s-» или без
            m = next((c for c in cand if any(k in letters(c["prompt"]) for k in keys)), None)
            if m:
                pairs.append((f, m))
        # экран «фраза → вставка → почему» (t-inserts-plan-ui): файл, на который она ответила «нет» или «своя», не ставим
        pf = d / "inserts.plan.json"
        drop = rejected_insert_files(json.loads(pf.read_text(encoding="utf-8"))["items"]) if pf.is_file() else set()
        pairs += [(d / e["file"], {"phrase": e["phrase"], **({"no_cap": True} if e.get("no_cap") else {}), **({"own": True} if e.get("own") else {})}) for e in par.get("ins_extra", []) if (d / e["file"]).is_file() and e["file"] not in drop]  # вставки из библиотеки (10.11): файл + фраза, к которой он
        for f, m in pairs:
            pw = [re.sub(r"\W", "", w).lower() for w in re.sub(r"[.,?!«»—]", " ", m["phrase"]).split()]  # дефис не делит слово — как в ww («кодер-программист», 11.11)
            ww = [re.sub(r"\W", "", t).lower() for t, _, _ in words]
            best, bi = 0.0, 0
            for i in range(max(1, len(ww) - len(pw) + 1)):
                r = difflib.SequenceMatcher(None, pw, ww[i:i + len(pw)]).ratio()
                if r > best:
                    best, bi = r, i
            ov = par["inserts"].get(f.name, {})
            start = ov.get("from", max(0.0, round(words[bi][1] - 0.2, 2)))
            trim = ov.get("trim_in", 0.0)
            clip = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                        capture_output=True, text=True, check=True).stdout)
            mx = round(max(1.0, clip - trim - 0.1), 2)  # дальше исходника вставки не тянем (иначе стоп-кадр/чёрное)
            ins.append({"file": f.name, "from": start, "len": min(ov.get("len", 4.0), mx), "max": mx, "trim_in": trim, "score": round(best, 2), **({"no_cap": True} if m.get("no_cap") else {}), **({"own": True} if m.get("own") else {})})
        ins = snap_inserts(schedule_inserts(ins, dur, par["min_gap"], par["min_base"]), caps)
        pub = REM / "public/etot" / f"{a.src}-{nn}"
        pub.mkdir(parents=True, exist_ok=True)
        shutil.copy(base, pub / "base.mp4")
        for x in ins:
            shutil.copy(d / x["file"], pub / x["file"])
        # capYIns: подпись по центру (подкаст) не прыгает на вставках (её правка 11.11: «0:03 субтитры заходят на заголовок, 0:07 текст скачет»)
        # её правка 12.11: «если у нас идет перечисление типа 1-2-3 то мы можем визуально цифру добавить» — номер пункта на слове-счётчике
        NUMW = {"во-первых": 1, "первое": 1, "во-вторых": 2, "второе": 2, "в-третьих": 3, "третье": 3, "в-четвёртых": 4, "четвёртое": 4}
        nums = [{"n": NUMW[k], "from": round(s0, 2), "to": round(min(dur, s0 + 2.4), 2)} for t, s0, _ in words if (k := re.sub(r"[^\w-]", "", t.lower())) in NUMW]
        if len({x["n"] for x in nums}) < 2 or par.get("no_lists"):  # одна цифра без пары — не перечисление (склейка «второе…» без «первого», 13.11)
            nums = []
        # стиль ЮДЖИСИ (knowledge/styles/yujisi.md, architecture/yujisi-engine-v0.1.md): подпись по одному слову, наклейки по смыслу
        def at_phrase(ph: str) -> float:
            pw = [re.sub(r"\W", "", w).lower() for w in re.sub(r"[.,?!«»—]", " ", ph).split()]
            ww = [re.sub(r"\W", "", t).lower() for t, _, _ in words]
            best, bi = 0.0, 0
            for i in range(max(1, len(ww) - len(pw) + 1)):
                r = difflib.SequenceMatcher(None, pw, ww[i:i + len(pw)]).ratio()
                if r > best:
                    best, bi = r, i
            return round(words[bi][1], 2)
        word_caps = []
        if par.get("cap_mode") == "word":
            for i, (t, s0, e0) in enumerate(words):
                # пробел внутри слова расшифровки оставляем: иначе «в Claude» слипается в «вclaude» (проверка кадром 14.11)
                w = " ".join(re.sub(r"[^\w%\s*-]", "", t).lower().split()).strip("-")
                if not w:
                    continue
                nxt = words[i + 1][1] if i + 1 < len(words) else e0
                # Критик 12.11: связки короче 0,25 с мелькают мусором — клеим к следующему слову («как минимум»)
                if word_caps and word_caps[-1].get("short") and s0 - word_caps[-1]["to"] < 0.15:
                    prev = word_caps.pop()
                    w, s0 = f"{prev['w']} {w}", prev["from"]
                word_caps.append({"w": w, "from": round(s0, 2), "to": round(nxt if nxt - e0 < 0.3 else e0 + 0.1, 2), **({"short": True} if e0 - s0 < 0.25 and " " not in w else {})})
        # 13.11 «в конце текст на текст»: концовка начинается после последнего слова (не раньше dur-2,6, не позже dur-1,2)
        stickers = []
        for k in [k for k in par.get("stickers", []) if k["file"] not in drop]:
            f = d / k["file"]
            if not f.is_file():
                continue
            s0 = k.get("from", at_phrase(k["phrase"]) if k.get("phrase") else 0.0)
            stickers.append({"src": f"etot/{a.src}-{nn}/{k['file']}", "from": s0, "to": round(min(dur, s0 + k.get("len", 2.6)), 2),
                             "x": k.get("x", 0.06), "y": k.get("y", 0.07), "w": k.get("w", 0.36), **({"h": k["h"]} if k.get("h") else {}), "video": f.suffix.lower() in (".mp4", ".mov", ".webm"), **({"zoom": k["zoom"]} if k.get("zoom") else {}),
                             **({"label": k["label"]} if k.get("label") else {}), **({"full": True} if k.get("full") else {}), **({"soft": True} if k.get("soft") else {})})
            shutil.copy(f, pub / k["file"])
        # Правило в коде (её правки 13.11 и 14.11 tf-content: «появляются друг за другом… потом совместно исчезают»):
        # наклейки, что встречаются на экране, — группа ≤ 2, общий старт, общий конец, висит ≤ 4 с. Всегда, не по флагу.
        stickers.sort(key=lambda k: k["from"])
        group: list = []
        # Вместе — только если вторая встаёт ≤ 1,5 с после первой (не уводим её от своей фразы); иначе прошлая группа
        # уходит в момент появления следующей — лесенки «одна за другой, потом все разом» не бывает.
        def _close(g: list, cut: float = 1e9) -> None:
            if g:
                s0 = g[0]["from"]
                end = round(min(dur, s0 + 4.0, max(x["to"] for x in g), max(cut, s0 + 1.0)), 2)
                for x in g:
                    x["from"], x["to"] = s0, end
        for k in stickers:
            if group and not k.get("full") and not group[0].get("full") and len(group) < 2 and k["from"] - group[0]["from"] <= 1.5:
                group.append(k)
            else:
                _close(group, k["from"])
                group = [k]
        _close(group)
        # Правило в коде (её правка 14.11 tf-content: «не видит одна вставка»): наклейки, висящие одновременно, не должны
        # закрывать друг друга (> 30 % площади), иначе сборка останавливается — правим раскладку, а не показываем ей.
        clash = []
        for i, p in enumerate(stickers):
            for q in stickers[i + 1:]:
                if p.get("full") or q.get("full") or p["from"] >= q["to"] or q["from"] >= p["to"]:
                    continue
                ph, qh = p.get("h", p["w"] * 9 / 16), q.get("h", q["w"] * 9 / 16)
                ix = max(0.0, min(p["x"] + p["w"], q["x"] + q["w"]) - max(p["x"], q["x"]))
                iy = max(0.0, min(p["y"] + ph, q["y"] + qh) - max(p["y"], q["y"]))
                if ix * iy > 0.3 * min(p["w"] * ph, q["w"] * qh):
                    clash.append(f"{p['src'].rsplit('/', 1)[-1]} ↔ {q['src'].rsplit('/', 1)[-1]} ({max(p['from'], q['from']):.1f} с)")
        if clash:
            st("error", "наклейки закрывают друг друга: " + "; ".join(clash), 100)
            sys.exit("наклейки закрывают друг друга (правило 14.11): " + "; ".join(clash))
        plan = {"video": f"etot/{a.src}-{nn}/base.mp4", "duration": round(dur, 2), "capY": par.get("capY") or 0.40, "capYIns": par.get("capY") or 0.40,  # на вставках подпись там же, где на базе (её правка 11.11: «подпись внизу видна всегда»; зона Reels сверху 270)
                **({"capBack": par["cap_back"]} if par.get("cap_back") else {}), **({"title": {"text": par["title"], "to": par.get("title_to") or 5.0, **({"style": par["title_style"]} if par.get("title_style") else {}), **({"sub": par["title_sub"]} if par.get("title_sub") else {}), **({"size": par["title_size"]} if par.get("title_size") else {})}} if par.get("title") else {}), **({"outro": {"text": par["outro"], "from": round(min(dur - 1.2, max(0.0, dur - (3.4 if par.get("outro_cover") else 2.6), (words[-1][2] + 0.15) if words else 0.0)), 2), **({"cover": par["outro_cover"]} if par.get("outro_cover") else {})}} if par.get("outro") else {}), "smallSize": par["small_size"], **({"capFont": par["cap_font"]} if par.get("cap_font") else {}), "bigScale": par["big_scale"],
                "captions": caps, **({"capMode": "word", "words": word_caps} if word_caps else {"capMode": par["cap_mode"]} if par.get("cap_mode") else {}), **({"stickers": stickers} if stickers else {}), **({"capX": par["cap_x"]} if par.get("cap_x") is not None else {}), **({"wordSmear": True} if par.get("word_smear") else {}), **({"wordPop": True} if par.get("word_pop") else {}), **({"zooms": [{"from": (z0 := z.get("from", at_phrase(z["phrase"]) if z.get("phrase") else 0.0)), "to": round(z0 + z.get("len", 1.3), 2), "scale": z.get("scale", 1.6)} for z in par["zooms"]]} if par.get("zooms") else {}), "lists": lists, **({"nums": nums} if nums else {}), **({"music": par["music"]} if par.get("music") else {}), **({"sfx": par["sfx"]} if par.get("sfx") else {}), **({"textStyle": par["text_style"]} if par.get("text_style") else {}), "inserts": [{"src": f"etot/{a.src}-{nn}/{x['file']}", "from": x["from"], "to": x["to"], "trimIn": x["trim_in"], **({"noCap": True} if x.get("no_cap") else {}), **({"own": True} if x.get("own") else {})} for x in ins]}
        if par.get("accents"):  # 15.11 её заказ: ключевые слова шрифтом заголовка (антиква) во всём ролике — [{phrase, text, len?}]
            acc = [{"from": (a0 := at_phrase(x["phrase"])), "to": round(min(dur, a0 + x.get("len", 2.2)), 2), "text": x["text"]} for x in par["accents"]]
            acc_top_m = par.get("acc_top") or acc_d.get("acc_top")  # acc_d (стиль аккаунта) fallback, если montage.json перебил null из старых DEFAULTS
            plan["ultra"] = {"phrases": [], "accents": acc, "color": "#E8E4AD"} | ({"accTop": acc_top_m} if acc_top_m else {})  # 17.11: высота акцентов из montage.json
            low = lambda t: set(re.sub(r"[^\wё ]", "", t.lower()).split())  # подпись-слово под тем же акцентом молчит (rule:0109)
            plan["words"] = [w for w in plan.get("words", []) if not any(x["from"] - .3 <= w["from"] < x["to"] and low(w["w"]) <= low(x["text"]) for x in acc)]
        elif par.get("auto_accents"):  # 24.11 её правило: ключевые мысли и перечисления — шрифтом заголовка вверху (dadaria-reels)
            auto_acc = []
            title_end = par.get("title_to") or 0.0  # 25.11: акцент не должен наслаиваться на заголовок (s25-02)
            for cap in caps:
                if cap.get("key") and cap["from"] >= title_end:
                    text = ((cap.get("small") or "") + " " + (cap.get("big") or "")).strip()
                    if len(re.sub(r"\W", "", text)) > 2:
                        auto_acc.append({"from": cap["from"], "to": round(min(dur, cap["to"] + 0.3), 2), "text": text})
            for lst in lists:
                for item in lst["items"]:
                    if len(re.sub(r"\W", "", item["label"])) > 2:
                        auto_acc.append({"from": item["from"], "to": round(min(dur, item["from"] + 1.8), 2), "text": item["label"]})
            if auto_acc:
                auto_acc.sort(key=lambda x: x["from"])
                # acc_top: acc_d (стиль аккаунта) главнее montage.json (там может быть null из старых DEFAULTS)
                acc_top_v = par.get("acc_top") or acc_d.get("acc_top")
                plan["ultra"] = {"phrases": [], "accents": auto_acc, "color": "#E8E4AD"} | ({"accTop": acc_top_v} if acc_top_v else {})
                low_a = lambda t: set(re.sub(r"[^\wё ]", "", t.lower()).split())
                plan["words"] = [w for w in plan.get("words", []) if not any(x["from"] - .3 <= w["from"] < x["to"] and low_a(w["w"]) <= low_a(x["text"]) for x in auto_acc)]
        # 24.11 её правило: небольшие зумы на ключевых фразах (dadaria-reels)
        # 24.11 её правило: зум минимум 3 сек, не чаще (резкие склейки при коротких)
        if par.get("auto_zooms") and not plan.get("zooms"):
            zoom_caps = [c for c in caps if c.get("key") and c["to"] - c["from"] >= 3.0][:6]
            if zoom_caps:
                plan["zooms"] = [{"from": c["from"], "to": c["to"], "scale": 1.06} for c in zoom_caps]
        # 16.11: наклейка не встаёт на заголовок (в рамке Instagram они делят одно место; проверено кадром).
        # Заголовок уходит с первой наклейкой, но держится не меньше 2,8 с; наклейки, начавшиеся раньше, ждут его ухода.
        small = list(plan.get("stickers") or [])  # 16.11 «Клуб»: и вставка во весь кадр не идёт под заголовок (текст на тексте)
        if plan.get("title") and small:
            plan["title"]["to"] = t_end = round(max(2.8, min(plan["title"]["to"], min(k["from"] for k in small))), 2)
            moved = set()
            for k in small:
                if k["from"] < t_end:
                    k["from"] = t_end
                    moved.add(id(k))
            # сдвинутая из-под заголовка вставка короче 1,5 с — мелькание, убрать (16.11 «Клуб»: 0,03 и 0,4 с); остальные не трогать
            plan["stickers"] = [k for k in plan["stickers"] if id(k) not in moved or k["to"] - k["from"] >= 1.5]
        (d / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "montage.json").write_text(json.dumps({k: par[k] for k in DEFAULTS if k != "inserts"} | {"inserts": par["inserts"]}, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "inserts.json").write_text(json.dumps(ins, ensure_ascii=False), encoding="utf-8")
        if a.plan_only:
            st("done", "план обновлён", 100)
            return
        # Правило в коде (её правки 12.11, 14.11: «нужно снова согласовывать вставки»): без её ответа на каждую вставку
        # на экране «Вставки» не рендерим. Ночью — --unapproved, черновик получает метку «не согласовано».
        items = json.loads(pf.read_text(encoding="utf-8")).get("items", []) if pf.is_file() else []
        unanswered = [i.get("file") or i.get("phrase", "?") for i in items if not i.get("verdict")]
        if (not pf.is_file() or unanswered) and (ins or stickers):
            why = "нет плана вставок (inserts.plan.json)" if not pf.is_file() else f"без её ответа: {len(unanswered)} — " + ", ".join(map(str, unanswered[:5]))
            night = time.localtime().tm_hour >= 23 or time.localtime().tm_hour < 8  # 14.11: «Ленту» собрали без ответов днём, через 48 минут после вопроса
            # 15.11 её решение: «я согласовывала вставки чтобы ты научился теперь пробуй сразу их ставить сам» — ворота сняты,
            # вставки ставит Claude; пункт без ответа просто помечается (night/--unapproved оставлены для совместимости)
            print("вставки без её ответа (ставит Claude, решение 15.11):", why, "| ночь" if night else "", "| --unapproved" if a.unapproved else "")
            plan["unapproved"] = True
            (d / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
            print("⚠ не согласовано:", why)
        PORT = 3300 + (zlib.crc32(a.src.encode()) % 60) * 40 + a.n  # порт зависит от источника: у разных источников один № не сталкивается (13.11)
        while True:  # занят другим рендером (хэши разных источников могут совпасть) — берём следующий свободный
            with socket.socket() as sk:
                if sk.connect_ex(("127.0.0.1", PORT)) != 0:
                    break
            PORT += 1
        st("run", "жду: Mac не горячий и нет другого рендера", 14)
        from heat_guard import wait_ok  # t-heat-guard (15.11): одна тяжёлая задача за раз, без перегрева
        wait_ok(kind="final" if HQ or "ЧИСТОВЫЕ" in str(OUT) else "draft")  # 17.11: черновики ей — первыми
        st("run", "рендер", 15)
        target = OUT / f"нарезка-{tag}{nn}-ЭТОТ.mp4"
        outf = OUT / f".нарезка-{tag}{nn}-candidate-{time.time_ns()}.mp4"
        props = d / "props.json"
        props.write_text(json.dumps({"plan": plan}, ensure_ascii=False), encoding="utf-8")
        patch = os.environ.get("ETOT_PATCH")  # 27.11: «a-b» в секундах — рендер только куска и вклейка в готовый ролик
        final_out, outf = outf, (outf.with_name(outf.stem + "-patch.mp4") if patch and target.exists() else outf)
        pf = [f"--frames={int(float(patch.split('-')[0]) * FPS)}-{int(float(patch.split('-')[1]) * FPS) - 1}"] if outf != final_out else []
        p = subprocess.Popen(["npx", "remotion", "render", "Etot-Clip", str(outf), *pf, f"--props={props}", "--concurrency=" + os.environ.get("ETOT_CONC", "2"), "--port=" + str(PORT), *(["--scale=0.5", "--crf=32"] if os.environ.get("ETOT_DRAFT") else ["--crf=" + os.environ.get("ETOT_CRF", "16")])],
                             cwd=REM, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            m = re.search(r"Rendered (\d+)/(\d+)", line)
            if m:
                st("run", "рендер", 15 + int(80 * int(m[1]) / int(m[2])))
        if p.wait() != 0:
            raise RuntimeError("рендер Remotion не удался")
        black = black_frames(outf)
        if black:  # ловушка 13.11: OffthreadVideo изредка отдаёт пустой кадр героя → рендер ещё раз
            st("run", f"чёрные кадры {black} — рендер заново", 50)
            run(["npx", "remotion", "render", "Etot-Clip", str(outf), f"--props={props}", "--concurrency=" + os.environ.get("ETOT_CONC", "2"), "--port=" + str(PORT), *(["--scale=0.5", "--crf=32"] if os.environ.get("ETOT_DRAFT") else ["--crf=" + os.environ.get("ETOT_CRF", "16")])], cwd=REM)
            if (black := black_frames(outf)):
                raise RuntimeError(f"чёрные кадры после повторного рендера: {black}")
        if outf != final_out:
            splice(target, outf, float(patch.split("-")[0]), final_out)
            outf = final_out
        accept_render(outf, target)
        st("done", "готово", 100)
    except Exception as e:  # noqa: BLE001
        st("failed", str(e)[:200])
        raise


if __name__ == "__main__":
    main()
