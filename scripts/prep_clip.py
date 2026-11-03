"""Подготовка одного клипа-монолога к плану «как Ната» (30.10.2026): вырезы (паразиты «а-а/э-э» по расшифровке + свои), нарезка по VAD,
расшифровка, красота без цветокора, дорезка пауз, итоговая расшифровка и лица.

Запуск: .venv/bin/python -I scripts/prep_clip.py <папка_проекта> <клип> '[[от, до], ...]'   (свои вырезы в секундах исходника, можно '[]')
Берёт inbox/<папка>/<клип>.MOV и data/<папка>/<клип>.json (расшифровка исходника). Результат: public/<папка>/<папка>-final.mp4,
<папка>-words.json, <папка>-faces.json (имя результата = <клип>, чтобы в одной папке были разные ролики).
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

d, clip, extra = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else []
P = ".venv/bin/python"
words = json.loads(Path(f"data/{d}/{clip}.json").read_text())
cuts = [list(c) for c in extra]
for w in words:
    if re.fullmatch(r"(а-а|э-э|э|м-м|эм|а-а-а)[,.]?", w["text"].strip().lower()):
        cuts.append([round(w["startMs"] / 1000 - 0.02, 2), round(w["endMs"] / 1000 + 0.03, 2)])
ep = Path(f"data/{d}/edits.json")
allcuts = json.loads(ep.read_text(encoding="utf-8")) if ep.exists() else {}
allcuts[clip] = cuts  # вырезы разных клипов одной папки лежат в одном файле
ep.write_text(json.dumps(allcuts, ensure_ascii=False), encoding="utf-8")
env = {**os.environ, "CUT_DIR": d}
out = f"public/{d}/{clip}"
subprocess.run([P, "-I", "scripts/make_nata_cut.py", clip, clip], check=True, env=env)
subprocess.run([P, "scripts/gigaam_transcribe.py", f"public/{d}/{clip}-cut.mp4", f"{out}-cut-words.json"], check=True)
subprocess.run([P, "-I", "scripts/nata_beauty.py", f"public/{d}/{clip}-cut.mp4", f"{out}-graded-cut.mp4"], check=True)
subprocess.run([P, "-I", "scripts/tighten_pauses.py", f"{out}-graded-cut.mp4", f"{out}-final.mp4", f"{out}-tight.json", "--words", f"{out}-cut-words.json"], check=True)
subprocess.run([P, "scripts/gigaam_transcribe.py", f"{out}-final.mp4", f"{out}-words.json"], check=True)
subprocess.run([P, "-I", "scripts/tools/faces_xy.py", f"{out}-final.mp4", f"{out}-faces.json"], check=True)
print("готово", out)
