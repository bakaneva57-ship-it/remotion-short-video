#!/usr/bin/env python3
"""Перекройка нарезки по её правкам: монтажный список слов (edl.json) → новая база без пауз + words.json с новыми таймкодами.
Использование: python3 tools/clip_edl.py <источник> <№>   (список: projects/dadaria-reels/media/clip-inserts/<источник>/<№>/edl.json)
edl.json: {"segments": [{"from": i0, "to": i1, "drop": [idx…], "end": секунды(необяз.), "join": "fade"(плавная склейка с прошлым куском, 0,3 с)}, …], "text": {"idx": "новый текст"}, "max_gap": 0.8(необяз.: резать паузы длиннее, с)}
Сегменты идут в том порядке, как их надо склеить (хук можно поставить первым). Оригиналы базы и слов сохраняются в v1/ один раз.
После перекройки запустить сборку: curl -X POST 127.0.0.1:8765/api/clips/<источник>/<№>/render (или tools/etot_build.py)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
OUT = Path.home() / "Movies" / "Ролики" / "ЧЕРНОВИКИ" / "нарезка"
PAD_IN, PAD_OUT = 0.08, 0.12


def main() -> None:
    src, n = sys.argv[1], int(sys.argv[2])
    d = HOME / "projects/dadaria-reels/media/clip-inserts" / src / f"{n:02d}"
    tag = "" if src.lower() == "dmqlbk4awmg" else src.lower() + "-"  # как в etot_build: у пастора имена без источника
    base = OUT / f"нарезка-{tag}{n:02d}-вариант-Б-без-пауз.mp4"
    v1 = d / "v1"
    if not v1.exists():  # оригиналы один раз, чтобы можно было вернуться
        v1.mkdir()
        shutil.copy2(d / "words.json", v1 / "words.json")
        shutil.copy2(base, v1 / base.name)
    words = json.loads((v1 / "words.json").read_text(encoding="utf-8"))  # всегда от оригинала
    edl = json.loads((d / "edl.json").read_text(encoding="utf-8"))
    s = lambda i: words[i]["startMs"] / 1000
    e = lambda i: words[i]["endMs"] / 1000
    FADE = 0.3
    cuts, joins, new_words, t_out = [], [], [], 0.0
    for seg in edl["segments"]:
        drop = set(seg.get("drop", []))
        run = [i for i in range(seg["from"], seg["to"] + 1)]
        parts, cur = [], []
        for i in run:
            if i in drop:
                if cur:
                    parts.append(cur)
                cur = []
            else:
                cur.append(i)
        if cur:
            parts.append(cur)
        mg = edl.get("max_gap")  # паузы длиннее max_gap секунд режем: пауза между словами остаётся ≈ 0,2 с
        if mg:
            split = []
            for p in parts:
                c = [p[0]]
                for i in p[1:]:
                    if s(i) - e(c[-1]) > mg:
                        split.append(c)
                        c = []
                    c.append(i)
                split.append(c)
            parts = split
        for k, p in enumerate(parts):
            a = s(p[0]) - PAD_IN
            if p[0] > 0:
                a = max(a, (e(p[0] - 1) + s(p[0])) / 2)
            end = seg["end"] if (seg.get("end") and k == len(parts) - 1) else e(p[-1]) + PAD_OUT
            if p[-1] + 1 < len(words) and not (seg.get("end") and k == len(parts) - 1):
                end = min(end, (e(p[-1]) + s(p[-1] + 1)) / 2 + 0.05)
            a = max(a, 0.0)
            fade = bool(cuts) and k == 0 and seg.get("join") == "fade"
            if fade:
                t_out -= FADE  # кусок начинается на 0,3 с раньше: перекрытие с прошлым
            for i in p:
                new_words.append({**words[i], "startMs": round((s(i) - a + t_out) * 1000), "endMs": round((min(e(i), end) - a + t_out) * 1000),
                                  "text": edl.get("text", {}).get(str(i), words[i]["text"])})
            cuts.append((a, end))
            joins.append(fade)
            t_out += end - a
    fc = []
    for k, (a, b) in enumerate(cuts):
        fc.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,fps=30,settb=1/30[v{k}];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,"
                  f"afade=t=in:d=0.02,afade=t=out:st={max(0.0, b - a - 0.02):.3f}:d=0.02[a{k}]")
    cv, ca, clen = "[v0]", "[a0]", cuts[0][1] - cuts[0][0]
    for k in range(1, len(cuts)):
        ln = cuts[k][1] - cuts[k][0]
        if joins[k]:
            fc.append(f"{cv}[v{k}]xfade=transition=fade:duration={FADE}:offset={clen - FADE:.3f}[vx{k}];{ca}[a{k}]acrossfade=d={FADE}[ax{k}]")
            clen += ln - FADE
        else:
            fc.append(f"{cv}{ca}[v{k}][a{k}]concat=n=2:v=1:a=1[vc{k}][ax{k}];[vc{k}]settb=1/30[vx{k}]")
            clen += ln
        cv, ca = f"[vx{k}]", f"[ax{k}]"
    fc.append(f"{cv}null[v];{ca}anull[a]")
    tmp = base.with_suffix(".new.mp4")
    cut = lambda src_f, dst_f: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src_f), "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                                              "-r", "30", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(dst_f)], check=True)
    wide = OUT / f"нарезка-{tag}{n:02d}-широкий-без-пауз.mp4"
    mf = d / "montage.json"
    if wide.is_file() and mf.is_file() and json.loads(mf.read_text(encoding="utf-8")).get("layout") == "mix":
        # подкаст с миксом планов: режем ШИРОКИЙ кадр и считаем микс заново, чтобы хук в начале был крупно (solo), а не в раскладке исходного места
        if not (v1 / wide.name).exists():
            shutil.copy2(wide, v1 / wide.name)
        tmpw = wide.with_suffix(".new.mp4")
        cut(v1 / wide.name, tmpw)
        subprocess.run([str(HOME / "engine/remotion/.venv/bin/python"), str(HOME / "tools/mix_layout.py"), str(tmpw), str(tmp), "--json", str(d / "mix.json")], check=True)
        tmpw.unlink()
    else:
        cut(v1 / base.name, tmp)
    tmp.replace(base)
    (d / "words.json").write_text(json.dumps(new_words, ensure_ascii=False), encoding="utf-8")
    ed = d / "words.edited.json"
    if ed.is_file():  # её старая правка текста относилась к старому порядку слов
        ed.rename(d / "v1" / "words.edited.json")
    print(f"перекроено: {len(cuts)} кусков, {t_out:.1f} с, слов {len(new_words)}")


main()
