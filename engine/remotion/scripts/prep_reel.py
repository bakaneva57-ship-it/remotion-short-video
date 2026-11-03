"""Подготовка ролика из НЕСКОЛЬКИХ клипов (30.10.2026): вырезы паразитов «а-а/э-э» по расшифровке каждого клипа + свои, склейка клипов
по порядку, расшифровка, красота без цветокора, дорезка пауз, итоговая расшифровка и лица.

Запуск: .venv/bin/python -I scripts/prep_reel.py <папка> <имя> <клип1,клип2,...> ['{"клип": [[от, до], ...]}']
Берёт inbox/<папка>/<клип>.MOV и data/<папка>/<клип>.json. Результат: public/<папка>/<имя>-final.mp4, <имя>-words.json, <имя>-faces.json.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

d, name, clips = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
extra = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
P = ".venv/bin/python"
edits = {}
for clip in clips:
    words = json.loads(Path(f"data/{d}/{clip}.json").read_text())
    cuts = [list(c) for c in extra.get(clip, [])]
    for w in words:
        if re.fullmatch(r"(а-а|э-э|э|м-м|эм|а-а-а)[,.]?", w["text"].strip().lower()):
            cuts.append([round(w["startMs"] / 1000 - 0.02, 2), round(w["endMs"] / 1000 + 0.03, 2)])
    edits[clip] = cuts
Path(f"data/{d}/edits-{name}.json").write_text(json.dumps(edits, ensure_ascii=False), encoding="utf-8")
env = {**os.environ, "CUT_DIR": d, "EDITS_FILE": f"data/{d}/edits-{name}.json"}
out = f"public/{d}/{name}"
subprocess.run([P, "-I", "scripts/make_nata_cut.py", name, *clips], check=True, env=env)
subprocess.run([P, "scripts/gigaam_transcribe.py", f"{out}-cut.mp4", f"{out}-cut-words.json"], check=True)
subprocess.run([P, "-I", "scripts/nata_beauty.py", f"{out}-cut.mp4", f"{out}-graded-cut.mp4"], check=True)
subprocess.run([P, "-I", "scripts/tighten_pauses.py", f"{out}-graded-cut.mp4", f"{out}-final.mp4", f"{out}-tight.json", "--words", f"{out}-cut-words.json"], check=True)
subprocess.run([P, "scripts/gigaam_transcribe.py", f"{out}-final.mp4", f"{out}-words.json"], check=True)
subprocess.run([P, "-I", "scripts/tools/faces_xy.py", f"{out}-final.mp4", f"{out}-faces.json"], check=True)
for f in (f"{out}-cut.mp4", f"{out}-graded-cut.mp4"):  # промежуточные большие файлы не держим (диск)
    Path(f).unlink(missing_ok=True)
print("готово", out)
