"""Общая сборка плана «как Тенфолд Марк» (разговорный): слова → фразы 1–4 слова по речи → место подписи по лицу → окна/вставки встык.

Ролик = короткий файл scripts/plans/tenfold_<код>.py со своими FIX, ACCENT, вставками (см. tenfold_opus.py). Спецификация стиля:
knowledge/styles/tenfold.md; правила вставок: knowledge/rules/README.md (5.11 — вставка показывает, а не повторяет подпись).
"""
from __future__ import annotations

import json
from pathlib import Path

NO_SPLIT_AFTER = {"в", "на", "до", "у", "с", "и", "я", "что", "не", "ни", "по", "как", "во", "это", "мой", "так", "куча", "очень",
                  "за", "для", "все", "всё", "вот", "из", "от", "к", "о", "а", "но", "этот", "эта", "это", "свою", "свой",
                  "даже", "друг", "себе", "какую-то", "огромное", "огромный"}  # 6.11: «друг | другу», «и даже | наметить»
NAMES = ("Пусан", "Коре", "Япони", "Кита", "Москв", "Азиат", "Opus", "Claude", "Instagram", "ChatGPT", "Google", "Blender", "Seedance",
         "YouTube", "CapCut", "Gemini", "TikTok", "Reels", "Хормози", "Глеб", "Соломин")  # с заглавной; остальное строчными (стиль §2)
LOW_LIMIT = 0.78   # низ вставки не ниже 78 % (зона кнопок Reels)


def lower(s: str) -> str:
    if s.startswith(NAMES):
        return s
    for n in NAMES:  # латинский бренд с заглавной, даже если распознан строчными («chatGPT» → «ChatGPT», 6.11); русские — только как есть
        if n.isascii() and s.lower().startswith(n.lower()):
            return n + s[len(n):]
    return s[:1].lower() + s[1:]


def clean(s: str) -> str:
    """Пунктуация в подписи — как у автора: почти нет; оставляем только «?» (вопрос слышен и виден)."""
    return s.rstrip(".,—!;:…").replace("«", "").replace("»", "") if not s.endswith("?") else s.replace("«", "").replace("»", "")


def words(path: Path, fix: dict[int, str]) -> list[dict]:
    out = []
    for i, w in enumerate(json.loads(path.read_text())):
        text = fix.get(i, w["text"].strip())
        if not text:
            continue
        parts = text.split()
        a, b = w["startMs"] / 1000, w["endMs"] / 1000
        for k, p in enumerate(parts):
            out.append({"i": i, "text": p, "t": round(a + (b - a) * k / len(parts), 3), "end": round(a + (b - a) * (k + 1) / len(parts), 3)})
    return out


def phrases(ws: list[dict], accent: set[int], duration: float) -> list[dict]:
    out, cur = [], []
    for k, w in enumerate(ws):
        cur.append(w)
        nxt = ws[k + 1] if k + 1 < len(ws) else None
        stop = nxt is None or w["text"][-1] in ".,?!—" or (nxt["t"] - w["end"]) > 0.25 or len(cur) >= 4 or (w["end"] - cur[0]["t"]) > 1.2
        if nxt and w["i"] in accent and nxt["i"] not in accent:
            stop = True
        if nxt and nxt["i"] in accent and w["i"] not in accent and len(cur) >= 2:
            stop = True
        if stop and nxt and w["text"].lower().strip(",") in NO_SPLIT_AFTER and w["text"][-1] not in ".,?!—":
            if len(cur) < 4:
                stop = False
            else:  # предлог/союз не висит в конце фразы — переносим его в следующую («делала | с разными»)
                cur.pop()
                out.append(cur)
                cur = [w]
                continue
        if stop and nxt and w["i"] in accent and nxt["i"] in accent and w["text"][-1] not in ".?!" and len(cur) < 5:
            stop = False
        if stop:
            out.append(cur)
            cur = []
    merged: list[list[dict]] = []  # вспышки < 0,4 с — склеить с соседней (не через точку)
    for p in out:
        short = p[-1]["end"] - p[0]["t"] < 0.4 or merged and merged[-1][-1]["end"] - merged[-1][0]["t"] < 0.4
        if merged and short and len(merged[-1]) + len(p) <= 4 and merged[-1][-1]["text"][-1] not in ".?!":
            merged[-1] = merged[-1] + p
        else:
            merged.append(p)
    res = []
    for n, p in enumerate(merged):
        nxt_start = merged[n + 1][0]["t"] if n + 1 < len(merged) else duration
        res.append({"from": round(p[0]["t"], 3), "to": round(min(nxt_start, p[-1]["end"] + 0.5), 3), "accent": any(w["i"] in accent for w in p),
                    "words": [{"text": lower(clean(w["text"])), "t": w["t"], "accent": w["i"] in accent}
                              for w in p]})
    return res


def chin_at(faces: list, a: float, b: float) -> float:
    """Низ лица ≈ cy + 0,47·размер (faces.json по секундам; сверено с Apple Vision 5.11)."""
    secs = [faces[s] for s in range(int(a), int(b) + 1) if s < len(faces) and faces[s]]
    return max((f[1] + 0.47 * f[2] for f in secs), default=0.6)


def place(ph: list[dict], faces: list) -> None:
    for p in ph:
        chin = chin_at(faces, p["from"], p["to"])
        p["y"] = round(min(0.80, max(0.705, chin + 0.06 + (0.05 if p["accent"] else 0))), 3)


def fit_inserts(ins: list[dict], faces: list) -> None:
    """Вставка внизу — от подбородка (+4 %) до 78 %: верх и высота в px кадра 1920, лицо не закрывается."""
    for i in ins:
        if i["kind"] in ("number",):
            continue
        top = int((chin_at(faces, i["from"], i["to"]) + 0.04) * 1920)
        room = int(LOW_LIMIT * 1920) - top
        if i["kind"] == "screen":
            i["top"], i["height"] = top, max(240, min(i.get("height", 420), room - 46))
        elif i["kind"] in ("comment",):
            i["top"] = top + max(0, room - 130)
        elif i["kind"] in ("banned", "chart"):
            i["top"] = top
        else:
            i["top"], i["height"] = top, max(320, min(i.get("height", 640), room))


def snap_end(items: list[dict], ph: list[dict]) -> None:
    """Вставка/окно уходит до начала фразы, на которую попадает её конец (подпись не остаётся наверху на пустом фоне)."""
    for w in items:
        if w["kind"] == "number":  # цифра-хук наверху: подпись внизу, место не меняется — не стыкуем
            continue
        cut = next((p for p in ph if p["from"] < w["to"] < p["to"]), None)
        nxt = next((x for x in items if abs(x["from"] - w["to"]) < 0.05), None)
        if cut and not nxt:
            # до начала фразы, если вставка после этого живёт ≥ 1,5 с; иначе — до конца фразы (не схлопывать вставку)
            w["to"] = cut["from"] if cut["from"] - w["from"] >= 1.5 else cut["to"]


def remap(t: float, cuts: list[tuple[float, float]]) -> float:
    """Время исходника → время после вырезов (внутри выреза — его начало)."""
    out = t
    for a, b in cuts:
        if t >= b:
            out -= b - a
        elif t > a:
            out -= t - a
    return round(out, 3)


def recut(src: str, cuts: list[tuple[float, float]], dst: str) -> None:
    """Вырезать куски (повторы, «э-э») из видео; звук на стыках — короткое затухание через select без щелчка заметного уха.
    Пропускается, если dst свежее src. Пути от public/."""
    import subprocess
    a, b = Path("public") / src, Path("public") / dst
    if b.exists() and b.stat().st_mtime > a.stat().st_mtime:
        return
    expr = "+".join(f"between(t,{x:.3f},{y:.3f})" for x, y in cuts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a), "-vf", f"select='not({expr})',setpts=N/FRAME_RATE/TB",
                    "-af", f"aselect='not({expr})',asetpts=N/SR/TB", "-c:v", "libx264", "-crf", "15", "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(b)], check=True)


def _remap_plan(items: list[dict], cuts: list[tuple[float, float]]) -> None:
    for it in items:
        for k in ("from", "to", "verdict_at"):
            if k in it:
                it[k] = remap(it[k], cuts)
        if "items" in it:
            it["items"] = [[lab, remap(at, cuts)] for lab, at in it["items"]]


def apply_overrides(plan: dict, out: Path) -> None:
    """Выборы пользователя из Студии поверх плана (6.11, применяются скриптом без Claude): <план>.overrides.json рядом с
    планом — {"font": "Onest", "inserts": {"3": {"media": [...]}}} (номер вставки — по порядку в плане)."""
    ov_file = out.with_suffix(".overrides.json")
    if not ov_file.exists():
        return
    ov = json.loads(ov_file.read_text())
    if ov.get("font"):
        plan["font"] = ov["font"]
    for k, patch in (ov.get("inserts") or {}).items():
        if int(k) < len(plan["inserts"]):
            plan["inserts"][int(k)].update(patch)


def build(*, words_file: str, faces_file: str, out: str, video: str, duration: float, fix: dict[int, str], accent: set[int],
          windows: list[dict], inserts: list[dict], nick: list[dict], end: dict, hook: dict | None = None, doubts: list[str] | None = None,
          music: dict | None = None, zone: str = "auto", cuts: list[tuple[float, float]] | None = None, low: bool = False) -> dict:
    ws = words(Path(words_file), fix)
    if cuts:  # повторы вырезаны из видео (recut): слова в вырезах убираем, остальные и все времена плана сдвигаем
        ws = [{**w, "t": remap(w["t"], cuts), "end": remap(w["end"], cuts)} for w in ws
              if not any(a <= (w["t"] + w["end"]) / 2 < b for a, b in cuts)]
        duration = remap(duration, cuts)
        _remap_plan(windows + inserts + nick + ([hook] if hook else []), cuts)
        end = {**end, "from": remap(end["from"], cuts)}
    ph = phrases(ws, accent, duration)
    faces = json.loads(Path(faces_file).read_text())
    place(ph, faces)
    fit_inserts(inserts, faces)
    snap_end(windows + inserts, ph)
    # длина — по видео и последнему слову (6.11: агенты передавали длину то исходника, то уже после вырезов — вырезы вычитались
    # дважды, хвост «описание» терялся; расшифровка бывает длиннее видео на 0,2 с — финал вставал после конца ролика)
    import subprocess
    vlen = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                          str(Path("public") / video)]))
    duration = round(min(vlen - 0.02, max(duration, ws[-1]["end"] + 0.15)), 2)
    end = {**end, "from": min(max(end["from"], round(ws[-1]["end"] + 0.1, 2)), round(duration - 0.05, 2))}  # финал — после последнего слова, не позже конца
    tops = [f[1] - 0.47 * f[2] for f in faces if f]  # верх лица по секундам; над ним кепка/волосы ≈ 0,11 кадра
    # не выше 0,16: две строки (66 + 96 px) по центру y должны быть ниже верхней зоны Reels 220 px (Критик 6.11)
    top_y = round(max(0.16, min(0.21, (min(tops) if tops else 0.3) - 0.11)), 3)
    plan = {"video": video, "duration": duration, "top_y": top_y, "phrases": ph, "windows": windows, "inserts": inserts, "nick": nick, "end": end,
            "doubts": doubts or [], **({"hook": hook} if hook else {}), **({"music": music} if music else {}), "zone": zone, "low": low}
    apply_overrides(plan, Path(out))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    if Path(out).name.startswith("tf-"):
        registry(Path(out).parent)
    acc = sum(p["accent"] for p in ph)
    print(f"{out}: фраз {len(ph)}, акцентов {acc} ({acc / max(len(ph), 1):.0%}), слов в фразе {sum(len(p['words']) for p in ph) / max(len(ph), 1):.1f}, "
          f"вставок {len(inserts)}, окон {len(windows)}")
    return plan


def registry(folder: Path) -> None:
    """Реестр партии (6.11): каждый src/tenfold/tf-*.json — композиция Tenfold-<код> без ручной правки Root.tsx."""
    plans = sorted(folder.glob("tf-*.json"))
    plans = [q for q in plans if not q.name.endswith(".overrides.json")]
    names = [q.stem.replace("-", "_") for q in plans]
    lines = ["// Создаётся сам (scripts/plans/tenfold_lib.py → registry): планы партии tf-*.json → композиции Tenfold-<код>. Руками не править.",
             'import type { TenfoldPlan } from "./TenfoldTalk";']
    lines += [f'import {n} from "./{q.name}";' for n, q in zip(names, plans)]
    lines.append("export const TENFOLD_BATCH: { id: string; plan: TenfoldPlan }[] = [")
    lines += [f'  {{ id: "Tenfold-{q.stem}", plan: {n} as unknown as TenfoldPlan }},' for n, q in zip(names, plans)]
    lines.append("];")
    (folder / "registry.ts").write_text("\n".join(lines) + "\n")
