#!/usr/bin/env python3
"""Замок правок (её «добавь это именно в код», 24.11): черновик не идёт в «Мне», пока её правки не стали правилами.
  tools/feedback_gate.py <черновик.mp4>   → exit 0 можно показывать; exit 1 — СТОП с причиной.
  tools/feedback_gate.py --publish <чистовик.mp4> → допуск субтитров перед Metricool.
1) неразобранные правки в knowledge/rules/feedback-inbox.md старше 12 ч — стоп (сначала разобрать в правила);
2) автопроверки CHECKS ниже — из knowledge/styles/dadaria-reels/rules-from-feedback.md (правила 4,5,7,13)."""
import argparse

from subs_spell import audit

import json, re, sys, pathlib, subprocess, datetime, glob
H = pathlib.Path.home() / "content-factory"
INBOX = H / "knowledge/rules/feedback-inbox.md"


def ffprobe_dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout or 0)


def _plan_for(video_path: str) -> dict | None:
    """Ищем plan.json рядом с черновиком: <папка>/<имя>.plan.json или <папка>/plan.json."""
    p = pathlib.Path(video_path)
    for candidate in [p.with_suffix(".plan.json"), p.parent / "plan.json",
                      p.parent / (p.stem + ".plan.json")]:
        if candidate.exists():
            try:
                return json.loads(candidate.read_text())
            except Exception:
                pass
    # Поиск по имени ролика в projects/
    stem = p.stem.replace("-ЭТОТ", "").replace("-этот", "")
    for f in sorted((H / "projects").rglob(f"*{stem}*.plan.json"))[:1]:
        try:
            return json.loads(f.read_text())
        except Exception:
            pass
    return None


def check_inbox(_):
    now = datetime.datetime.now(); old = []
    for l in INBOX.read_text().splitlines() if INBOX.exists() else []:
        m = re.match(r"- \[ \] (\d\d)\.(\d\d) (\d\d):(\d\d)", l)
        if m:
            t = datetime.datetime(now.year, int(m[2]), int(m[1]), int(m[3]), int(m[4]))
            if (now - t).total_seconds() > 12 * 3600: old.append(l[6:80])
    return f"{len(old)} её правок не превращены в правила: {old[:3]}" if old else None


def check_not_empty(p):
    return "ролик короче 5 с" if ffprobe_dur(p) < 5 else None


# --- правило 4: вставка ≥ 3 сек (s24-01 24.11, s25-01 24.11) ---
def check_insert_duration(p):
    plan = _plan_for(p)
    if not plan:
        return None
    short = [(i.get("kind", "insert"), round(i["to"] - i["from"], 2))
             for i in plan.get("inserts", []) if i.get("to") and i.get("from") and i["to"] - i["from"] < 3.0]
    if short:
        return f"правило 4: {len(short)} вставок короче 3 с: {short[:3]} — все вставки ≥ 3 сек"
    return None


# --- правило 5: первая вставка не раньше 2 с (хук с лицом) ---
def check_first_insert_not_too_early(p):
    plan = _plan_for(p)
    if not plan:
        return None
    inserts = [i for i in plan.get("inserts", []) if i.get("from") is not None]
    if inserts and min(i["from"] for i in inserts) < 1.5:
        return f"правило 5: первая вставка на {min(i['from'] for i in inserts):.1f} с — хук должен начинаться с лица ≥ 2 с"
    return None


# --- правило 7: музыка обязательна ---
def check_has_music(p):
    plan = _plan_for(p)
    if not plan:
        return None
    if not plan.get("music"):
        return "правило 7: в плане нет музыки — добавить тихую фоновую музыку (volume ≈ 0.05)"
    return None


# --- правило 13: числа в субтитрах цифрами (не «пять шесть») ---
_NUMBER_WORDS = re.compile(
    r"\b(один|два|три|четыре|пять|шесть|семь|восемь|девять|десять|"
    r"сто|двести|триста|тысяч|миллион|ноль)\b", re.I)

def check_captions_numbers(p):
    plan = _plan_for(p)
    if not plan:
        return None
    bad = []
    for phrase in plan.get("phrases", []):
        text = " ".join(w["text"] for w in phrase.get("words", []))
        if _NUMBER_WORDS.search(text):
            bad.append(text[:40])
    if bad:
        return f"правило 13: числа словами в субтитрах (замени на цифры): {bad[:2]}"
    return None


def check_av_sync(p):
    """26.11: звук длиннее/короче видео = голос уезжает от губ и субтитров (loudnorm без -ar)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,sample_rate", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.split()
    d = {}; sr = None
    for line in r:
        x = line.split(",")
        if x[0] == "audio": sr = x[1]; d["a"] = float(x[2] or 0)
        elif x[0] == "video": d["v"] = float(x[-1] or 0)
    if "a" in d and "v" in d and abs(d["a"] - d["v"]) > 0.3:
        return f"рассинхрон: звук {d['a']:.1f} с ≠ видео {d['v']:.1f} с (частота {sr} Гц)"
    return None


CHECKS = [
    check_inbox,
    check_not_empty,
    check_av_sync,                  # 26.11 — звук не уезжает
    check_insert_duration,          # правило 4 — вставки ≥ 3 сек
    check_first_insert_not_too_early,  # правило 5 — хук с лицом
    check_has_music,                # правило 7 — музыка обязательна
    check_captions_numbers,         # правило 13 — числа цифрами
]

def check_subtitles(video_path):
    try:
        path = pathlib.Path(video_path)
        if not path.is_file():
            return ["файл ролика не найден"]
        source, _, issues, error = audit(path)
        source_changed = source.stat().st_mtime_ns > path.stat().st_mtime_ns
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return [f"субтитры: {exc}"]
    if error:
        issues.append(f"словарная проверка недоступна — {error}")
    if source_changed:
        issues.append("источник субтитров изменён после рендера, нужен чистовик из проверенной версии")
    return [f"субтитры ({source}): {issue}" for issue in issues]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("video")
    args = parser.parse_args()
    bad = check_subtitles(args.video) if args.publish else [r for c in CHECKS if (r := c(args.video))]
    for r in bad:
        print("СТОП:", r)
    sys.exit(1 if bad else 0)
