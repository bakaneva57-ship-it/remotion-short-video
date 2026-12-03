#!/usr/bin/env python3
"""Съеденные слова (её «жёсткий проёб» 24.11, ролик «1,5 млн»; было и 10.11 №8). Сверка: что она сказала в исходнике
(words.raw.json) ↔ что реально звучит в собранной базе (распознаём заново GigaAM). Печатает каждое пропавшее/обрезанное место
с контекстом. Выход 1, если пропало хоть одно слово, которое не вырезано намеренно как повтор (edl.json "repeats": [[from,to],..] — индексы слов).
Запуск: engine/remotion/.venv/bin/python tools/speech_diff_check.py <папка момента clip-inserts/.../01> <база.mp4>"""
import difflib, json, re, subprocess, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parents[1]; REM = H / "engine/remotion"
d, base = Path(sys.argv[1]), Path(sys.argv[2])
n = lambda w: re.sub(r"[^\wё]", "", w.lower()).replace("telegram", "телеграм").replace("телеgram", "телеграм")
ld = lambda p: (lambda j: j["words"] if isinstance(j, dict) else j)(json.load(open(p)))
out_json = Path(tempfile.mkdtemp()) / "out.json"
subprocess.run([str(REM / ".venv/bin/python"), "scripts/gigaam_transcribe.py", str(base.resolve()), str(out_json)], cwd=REM, check=True, capture_output=True)
raw = [n(x["text"]) for x in ld(d / "words.raw.json")]
out = [n(x["text"]) for x in ld(out_json)]
edl = json.load(open(d / "edl.json")) if (d / "edl.json").is_file() else {}
ok_cut = {i for a, b in edl.get("repeats", []) for i in range(a, b)}
bad = 0
for op, a, b, c, e in difflib.SequenceMatcher(None, raw, out, autojunk=False).get_opcodes():
    if op == "equal" or op == "insert": continue
    lost = [i for i in range(a, b) if i not in ok_cut]
    if not lost: continue
    # 24.11: шум распознавания не считаем (клдкоде/клодкоде, «т» заикание, пустые токены). Пропажа = пропало ≥ 2 слов по ≥ 3 буквы
    # подряд, или кусок ≥ 8 букв сжался больше чем вдвое (обрезка посреди фразы: «со всем у меня есть…» → «всемутретьих»)
    # заикание/повтор слова подряд («настолько настолько», «вот это вот это») — убрать правильно
    if all(raw[i] in raw[max(0, i - 3):i] + raw[i + 1:i + 4] for i in lost): continue
    lost_txt = "".join(raw[i] for i in lost); got = "".join(out[c:e])
    real = [i for i in lost if len(raw[i]) >= 3]
    if difflib.SequenceMatcher(None, lost_txt, got).ratio() >= 0.7: continue  # слились/разбились токены, звук цел
    if not (len(real) >= 2 or (len(lost_txt) >= 8 and len(got) < 0.5 * len(lost_txt))): continue
    bad += 1
    print(f"ПРОПАЛО: …{' '.join(raw[max(0,a-4):a])} [{' '.join(raw[a:b])}] → [{' '.join(out[c:e])}] {' '.join(raw[b:b+4])}…")
print(f"итог: {bad} мест со съеденной речью" if bad else "итог: вся речь на месте")
sys.exit(1 if bad else 0)
