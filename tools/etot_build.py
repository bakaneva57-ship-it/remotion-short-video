#!/usr/bin/env python3
"""Сборка нарезки в стиле «ЭТОТ» из Студии: база (слайд сверху, спикер снизу, без пауз) + слова GigaAM + вставки + субтитры → рендер Remotion.
Использование: python3 tools/etot_build.py <источник> <№> <от_с> <до_с> [--plan-only]
Параметры монтажа: projects/dadaria-reels/media/clip-inserts/<источник>/<№>/montage.json (правятся в Студии, «Нарезка»).
Ход: тот же каталог, status.json {state, text, pct}."""
import argparse
import difflib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
OUT = Path.home() / "Movies" / "Ролики" / "ЧЕРНОВИКИ" / "нарезка"
REM = HOME / "engine" / "remotion"
FIX = {"человека.": "человеков.", "прихожаним,": "прихожанин,", "ночну": "начну", "бог?": "Бог?", "христос": "Христос", "есть": "если"}
DEFAULTS = {"small_size": 40, "big_scale": 0.8, "red_share": 0.25, "min_gap": 1.5, "inserts": {}}


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("n", type=int)
    ap.add_argument("t_from", type=float)
    ap.add_argument("t_to", type=float)
    ap.add_argument("--plan-only", action="store_true")
    a = ap.parse_args()
    d = HOME / "projects/dadaria-reels/media/clip-inserts" / a.src / f"{a.n:02d}"
    d.mkdir(parents=True, exist_ok=True)
    status = d / "status.json"

    def st(state: str, text: str, pct: int = 0) -> None:
        status.write_text(json.dumps({"state": state, "text": text, "pct": pct}, ensure_ascii=False), encoding="utf-8")

    try:
        st("run", "база и слова", 5)
        OUT.mkdir(parents=True, exist_ok=True)
        nn = f"{a.n:02d}"
        base = OUT / f"нарезка-{nn}-вариант-Б-без-пауз.mp4"
        if not base.is_file():
            video = next((HOME / "library/refs/youtube").glob(f"*/*{a.src.lower()}*/video.mp4"))
            raw = OUT / f"нарезка-{nn}-вариант-Б-слайд-сверху.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.t_from), "-t", str(a.t_to - a.t_from), "-i", str(video), "-filter_complex",
                 "[0:v]split[a][b];[a]crop=665:377:590:53,scale=1080:608:flags=lanczos[top];[b]crop=590:720:0:0,scale=1080:1312:flags=lanczos[bot];[top][bot]vstack",
                 "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(raw)])
            run([sys.executable, str(HOME / "tools/cut_pauses.py"), str(raw), str(base)])
        words_f = d / "words.json"
        if not words_f.is_file():
            run([str(REM / ".venv/bin/python"), str(REM / "scripts/gigaam_transcribe.py"), str(base), str(words_f)], cwd=REM)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(base)],
                                   capture_output=True, text=True, check=True).stdout)
        par = {**DEFAULTS, **(json.loads((d / "montage.json").read_text(encoding="utf-8")) if (d / "montage.json").is_file() else {})}
        words = []
        for x in json.loads(words_f.read_text(encoding="utf-8")):
            t = x["text"].strip()
            words.append((FIX.get(t, t), x["startMs"] / 1000, x["endMs"] / 1000))
        # фразы: до 5 слов, рвём по знакам и паузам
        chunks, cur = [], []
        for i, w in enumerate(words):
            cur.append(w)
            gap = (words[i + 1][1] - w[2]) if i + 1 < len(words) else 9
            if (re.search(r"[.,?!]$", w[0]) and len(cur) >= 2) or len(cur) >= 4 or gap > 0.5:
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        score = [max(len(re.sub(r"\W", "", t)) for t, _, _ in c) + (6 if any(re.search(r"\d", t) for t, _, _ in c) else 0) + (2 if len(c) >= 2 else 0)
                 for c in chunks]
        keys, k = set(), max(1, round(par["red_share"] * len(chunks)))
        for i in sorted(range(len(chunks)), key=lambda i: -score[i]):
            if len(keys) >= k:
                break
            if i - 1 not in keys and i + 1 not in keys:
                keys.add(i)
        caps = []
        for i, c in enumerate(chunks):
            txt = [t for t, _, _ in c]
            nxt = chunks[i + 1][0][1] if i + 1 < len(chunks) else c[-1][2] + 0.3
            row = {"from": round(c[0][1], 2), "to": round(min(nxt, c[-1][2] + 0.45), 2)}
            if i in keys and len(txt) >= 2:
                sm = 1 if len(txt) <= 3 else 2
                row |= {"key": True, "small": re.sub(r"[.,]$", "", " ".join(txt[:sm])), "big": re.sub(r"[.,]$", "", " ".join(txt[sm:]))}
            else:
                row |= {"key": False, "small": "", "big": re.sub(r"[.,]$", "", " ".join(txt))}
            caps.append(row)
        # вставки: загруженные файлы -> фразы по имени файла (имя Magnific = начало промпта)
        ins_json = HOME / "knowledge/clips" / f"inserts-{a.src}.json"
        cand = [i for i in json.loads(ins_json.read_text(encoding="utf-8")).get("inserts", []) if i["n"] == a.n] if ins_json.is_file() else []
        letters = lambda s: re.sub(r"[^a-z]", "", s.lower())
        ins = []
        for f in sorted(p for p in d.iterdir() if p.suffix.lower() in (".mp4", ".mov", ".webm")):
            fl = letters(f.stem).removeprefix("magnific")
            m = next((c for c in cand if letters(c["prompt"]).startswith(fl[:30])), None)
            if not m:
                continue
            pw = [re.sub(r"\W", "", w).lower() for w in re.sub(r"[.,?!«»—\-]", " ", m["phrase"]).split()]
            ww = [re.sub(r"\W", "", t).lower() for t, _, _ in words]
            best, bi = 0.0, 0
            for i in range(max(1, len(ww) - len(pw) + 1)):
                r = difflib.SequenceMatcher(None, pw, ww[i:i + len(pw)]).ratio()
                if r > best:
                    best, bi = r, i
            ov = par["inserts"].get(f.name, {})
            start = ov.get("from", max(0.0, round(words[bi][1] - 0.2, 2)))
            length = ov.get("len", 4.0)
            ins.append({"file": f.name, "from": start, "len": length, "trim_in": ov.get("trim_in", 0.0), "score": round(best, 2)})
        ins.sort(key=lambda x: x["from"])
        for i, x in enumerate(ins):  # без «мигания»: если между вставками меньше min_gap — стыкуем; первая не раньше 2 с
            x["from"] = max(x["from"], 2.0)
            x["to"] = min(round(x["from"] + x["len"], 2), dur)
            if i > 0 and x["from"] - ins[i - 1]["to"] < par["min_gap"]:
                ins[i - 1]["to"] = x["from"]
        pub = REM / "public/etot" / f"{a.src}-{nn}"
        pub.mkdir(parents=True, exist_ok=True)
        shutil.copy(base, pub / "base.mp4")
        for x in ins:
            shutil.copy(d / x["file"], pub / x["file"])
        plan = {"video": f"etot/{a.src}-{nn}/base.mp4", "duration": round(dur, 2), "capY": 0.40, "capYIns": 0.11, "smallSize": par["small_size"], "bigScale": par["big_scale"],
                "captions": caps, "inserts": [{"src": f"etot/{a.src}-{nn}/{x['file']}", "from": x["from"], "to": x["to"], "trimIn": x["trim_in"]} for x in ins]}
        (d / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "montage.json").write_text(json.dumps({k: par[k] for k in DEFAULTS if k != "inserts"} | {"inserts": par["inserts"]}, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "inserts.json").write_text(json.dumps(ins, ensure_ascii=False), encoding="utf-8")
        if a.plan_only:
            st("done", "план обновлён", 100)
            return
        st("run", "рендер", 15)
        outf = OUT / f"нарезка-{nn}-ЭТОТ.mp4"
        props = d / "props.json"
        props.write_text(json.dumps({"plan": plan}, ensure_ascii=False), encoding="utf-8")
        p = subprocess.Popen(["npx", "remotion", "render", "Etot-Clip", str(outf), f"--props={props}", "--concurrency=2", "--crf=20", "--port=3175"],
                             cwd=REM, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            m = re.search(r"Rendered (\d+)/(\d+)", line)
            if m:
                st("run", "рендер", 15 + int(80 * int(m[1]) / int(m[2])))
        if p.wait() != 0:
            raise RuntimeError("рендер Remotion не удался")
        st("done", "готово", 100)
    except Exception as e:  # noqa: BLE001
        st("failed", str(e)[:200])
        raise


if __name__ == "__main__":
    main()
