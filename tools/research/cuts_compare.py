"""Сравнение поиска склеек: наш moodboard (events) против PySceneDetect на ролике с известной разметкой (план «Делегируй»)."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path.home() / "content-factory/tools"))
import moodboard as M
from scenedetect import detect, AdaptiveDetector, ContentDetector

video = Path.home() / "Movies/Ролики/tretya3-делегируй-v2.mp4"
plan = json.loads((Path.home() / "content-factory/engine/remotion/src/nata/t3-plan.json").read_text())
truth = sorted({round(t, 2) for key in ("windows", "inserts") for w in plan.get(key, []) for t in (w["from"], w["to"])})

def score(found, tol=0.3):
    hit_t = sum(any(abs(t - f) <= tol for f in found) for t in truth)
    hit_f = sum(any(abs(t - f) <= tol for t in truth) for f in found)
    return f"найдено {len(found):3}  полнота {hit_t/len(truth):.0%}  точность {hit_f/max(len(found),1):.0%}"

print(f"разметка: {len(truth)} моментов (окна и вставки: появление и уход)")
ours = M.visual_events(video, 3)
psd = [x[0].seconds for x in detect(str(video), ContentDetector(threshold=8, min_scene_len=6))][1:]
union = sorted(ours + [f for f in psd if not any(abs(f - o) <= 0.3 for o in ours)])
both = [o for o in ours if any(abs(f - o) <= 0.3 for f in psd)]
for name, found in [("наш", ours), ("PySceneDetect 8", psd), ("любой из двух", union), ("оба согласны", both)]:
    print(f"{name:26} {score(found)}")
