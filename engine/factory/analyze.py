"""Авторазбор референса одной командой: мудборд (планы, ритм, палитра, лица) → движение камеры по планам →
расшифровка (GigaAM, только русская речь) → события в Базу + картинки (ключевые кадры, лист, палитра) в base/images.

Результаты разбора лежат рядом с видео: <папка рефа>/analysis/. Повторный разбор того же рефа пропускается (--force — заново,
новые события дописываются, старые остаются). Скрипты внутри не переписаны: tools/moodboard.py, scripts/camera_motion.py,
scripts/gigaam_transcribe.py.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from . import events as E
from .importers import _image, slug
from .paths import ENGINE, FACTORY, PYTHON

SCRIPTS = ENGINE / "scripts"


class AnalyzeError(RuntimeError):
    pass


def _py(args: list[str], cwd: Path = ENGINE) -> None:
    r = subprocess.run([str(PYTHON), "-I", *args], capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        raise AnalyzeError(f"{Path(args[0]).name}: {(r.stderr.strip().splitlines() or ['ошибка'])[-1]}")


def find_ref(ref: str) -> dict[str, Any]:
    for ev, _, _ in E.iter_events():
        if ev["type"] == "reference.added" and ev["subject"] == ref:
            return ev
    raise AnalyzeError(f"в Базе нет референса {ref} (сначала tools/factory fetch или импорт)")


def done_before(ref: str) -> bool:
    return any(ev["type"] == "analysis.done" and ev["subject"] == ref and ev["data"]["kind"] == "moodboard"
               for ev, _, _ in E.iter_events())


def analyze_ref(ref: str, *, lang: str | None = None, force: bool = False) -> dict[str, Any]:
    ref_ev = find_ref(ref)
    video = FACTORY / ref_ev["data"]["path"]
    if not video.exists():
        raise AnalyzeError(f"нет файла {video}")
    if done_before(ref) and not force:
        return {"ref": ref, "skipped": "разбор уже есть (--force — заново)"}
    out = video.parent / "analysis"
    out.mkdir(exist_ok=True)
    tag = slug(ref.split(":", 1)[1], 60)
    written: list[str] = []
    actor = "script:factory analyze ref"

    # 1. мудборд: планы, ритм, палитра, громкость, лица
    _py([str(FACTORY / "tools" / "moodboard.py"), str(video), str(out)], cwd=FACTORY)
    mb = json.loads((out / "moodboard.json").read_text())
    data = {"kind": "moodboard", "data_path": str((out / "moodboard.json").relative_to(FACTORY)), "shots": mb["shots"],
            "avg_shot": mb.get("avg_shot"), "median_shot": mb.get("median_shot"), "palette": mb.get("palette"),
            "loudness_lufs": mb.get("loudness_lufs"), "face_share": mb.get("face_share"),
            "sheet": _image(out / "sheet.jpg", f"sheets/{tag}.jpg"), "palette_image": _image(out / "palette.png", f"palettes/{tag}.png")}
    written.append(E.emit("analysis.done", ref, data, actor=actor)["id"])

    # 2. планы с ключевыми кадрами + движение камеры
    cuts = out / "cuts.txt"
    cuts.write_text("".join(f"{c}\n" for c in mb["cuts"]))
    cam_file = out / "camera.json"
    camera: list[dict[str, Any]] = []
    try:
        _py([str(SCRIPTS / "camera_motion.py"), str(video), str(cuts), str(cam_file)])
        camera = json.loads(cam_file.read_text())
        written.append(E.emit("analysis.done", ref, {"kind": "camera", "data_path": str(cam_file.relative_to(FACTORY)),
                                                     "classes": sorted({c["class"] for c in camera})}, actor=actor)["id"])
    except AnalyzeError as e:
        written.append(E.emit("job.failed", f"job:camera-{tag}", {"step": "analyze camera", "error": str(e)}, actor=actor)["id"])
    bounds = [0.0, *mb["cuts"], mb["duration"]]
    for n in range(1, len(bounds)):
        key = _image(out / "frames" / f"shot{n:03d}.jpg", f"keyframes/{tag}/shot{n:03d}.jpg")
        if not key:
            continue
        motion = next((c for c in camera if c["shot"] == n - 1), None)
        sd = {"from": bounds[n - 1], "to": bounds[n], "keyframe": key}
        if motion:
            sd["motion"] = {k: motion[k] for k in ("class", "zoom_total", "pan_x", "pan_y") if k in motion}
        written.append(E.emit("shot.detected", f"shot:{ref}#{n}", sd, actor=actor, refs=[ref])["id"])

    # 3. расшифровка (GigaAM знает только русский)
    info = ref_ev["data"].get("info")
    lang = lang or (json.loads((FACTORY / info).read_text()).get("language") if info and (FACTORY / info).exists() else None)
    transcript = None
    if lang == "ru":
        tr = out / "words.json"
        _py([str(SCRIPTS / "gigaam_transcribe.py"), str(video), str(tr)])
        transcript = str(tr.relative_to(FACTORY))
        written.append(E.emit("analysis.done", ref, {"kind": "transcript", "data_path": transcript, "lang": "ru"}, actor=actor)["id"])
    return {"ref": ref, "folder": str(out.relative_to(FACTORY)), "shots": mb["shots"], "avg_shot": mb.get("avg_shot"),
            "camera": {c: sum(1 for x in camera if x["class"] == c) for c in {x["class"] for x in camera}},
            "transcript": transcript or f"нет (язык: {lang or 'не известен'}; GigaAM — только русский)", "events": written}
