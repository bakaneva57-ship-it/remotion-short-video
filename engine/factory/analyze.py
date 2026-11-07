"""Разбор медиа → события Базы. Единое место, где мудборд и разбор исходников превращаются в события
(им пользуются и команды `analyze ref` / `footage`, и импорт старого знания).

analyze ref: мудборд (планы, ритм, палитра, лица) → движение камеры по планам → расшифровка (GigaAM, только русская речь).
Результаты лежат рядом с видео: <папка видео>/analysis/<имя видео>/ (своя папка у каждого видео: в старой раскладке
library/refs несколько рефов в одной папке). Повторный разбор того же рефа пропускается; --force — заново, и новые события
исправляют прежние (supersedes), а лишние старые планы отзываются (event.retracted): в журнале остаётся всё, в поиске — новое. Скрипты внутри не переписаны: tools/moodboard.py, tools/footage.py,
scripts/camera_motion.py, scripts/gigaam_transcribe.py.
"""
from __future__ import annotations

import json
import subprocess
from collections import Counter
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from . import events as E
from .paths import ENGINE, FACTORY, PROJECTS, PYTHON
from .util import LONG_VIDEO_S, copy_image, rel, slug

SCRIPTS = ENGINE / "scripts"
# make(type, subject, data, key, refs=None) → событие; команды и импорт передают свой (время, автор, постоянный id)
Make = Callable[..., dict[str, Any]]


class AnalyzeError(RuntimeError):
    pass


def _py(args: list[str], cwd: Path = ENGINE) -> subprocess.CompletedProcess:
    r = subprocess.run([str(PYTHON), "-I", *args], capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        raise AnalyzeError(f"{Path(args[0]).name}: {(r.stderr.strip().splitlines() or ['ошибка'])[-1]}")
    return r


def moodboard_events(mb_dir: Path, ref: str, tag: str, make: Make, camera: list[dict] | None = None) -> list[dict]:
    """analysis.done (moodboard) + shot.detected по планам с ключевым кадром (и движением камеры, если посчитано)."""
    mb = json.loads((mb_dir / "moodboard.json").read_text())
    data = {"kind": "moodboard", "data_path": rel(mb_dir / "moodboard.json"), "shots": mb["shots"],
            "avg_shot": mb.get("avg_shot"), "median_shot": mb.get("median_shot"), "palette": mb.get("palette"),
            "loudness_lufs": mb.get("loudness_lufs"), "face_share": mb.get("face_share"),
            "sheet": copy_image(mb_dir / "sheet.jpg", f"sheets/{tag}.jpg"),
            "palette_image": copy_image(mb_dir / "palette.png", f"palettes/{tag}.png")}
    evs = [make("analysis.done", ref, data, "moodboard")]
    motion = {c["shot"]: c for c in camera or []}
    bounds = [0.0, *mb["cuts"], mb["duration"]]
    for n in range(1, len(bounds)):
        key = copy_image(mb_dir / "frames" / f"shot{n:03d}.jpg", f"keyframes/{tag}/shot{n:03d}.jpg")
        if not key:
            continue
        sd: dict[str, Any] = {"from": bounds[n - 1], "to": bounds[n], "keyframe": key}
        if n - 1 in motion:
            sd["motion"] = {k: motion[n - 1][k] for k in ("class", "zoom_total", "pan_x", "pan_y") if k in motion[n - 1]}
        evs.append(make("shot.detected", f"shot:{ref}#{n}", sd, f"shot{n}", refs=[ref]))
    return evs


def footage_event(out: Path, project: str, make: Make, sheets_dir: str) -> dict:
    """footage.analyzed по папке разбора tools/footage.py + листы в base/images/<sheets_dir>/."""
    import re
    d = json.loads((out / "footage.json").read_text())
    sheets = [x for sh in sorted(out.glob("sheet-*.jpg")) if (x := copy_image(sh, f"{sheets_dir}/{sh.name}"))]
    cloud = re.search(r"только в iCloud: (\d+)", (out / "FOOTAGE.md").read_text())  # разбор неполный, если > 0
    return make("footage.analyzed", f"project:{project}",
                {"path": d["src"], "clips": len(d["clips"]), "report": rel(out / "FOOTAGE.md"), "sheets": sheets,
                 "in_cloud": int(cloud.group(1)) if cloud else 0}, "footage")


def _maker(actor: str) -> Make:
    return lambda t, s, d, key, refs=None: E.build(t, s, d, actor=actor, refs=refs)


def _replace_previous(ref: str, evs: list[dict], make: Make) -> list[dict]:
    """Повторный разбор: каждое новое событие исправляет живое прежнее того же вида (разбор по kind, план по номеру);
    прежние планы, которых в новом разборе нет, отзываются. Возвращает события-отзывы."""
    def key(e: dict) -> tuple[str, str]:
        return e["type"], e["data"]["kind"] if e["type"] == "analysis.done" else e["subject"]
    old = {key(e): e["id"] for e in E.iter_live()
           if (e["type"] == "analysis.done" and e["subject"] == ref)
           or (e["type"] == "shot.detected" and e["subject"].startswith(f"shot:{ref}#"))}
    for ev in evs:
        if (prev := old.pop(key(ev), None)):
            ev["supersedes"] = prev
    return [make("event.retracted", ref, {"reason": "повторный разбор: такого плана больше нет"}, f"retract-{k[1]}")
            | {"supersedes": prev} for k, prev in old.items() if k[0] == "shot.detected"]


def _info_lang(ref_ev: dict[str, Any]) -> str | None:
    info = ref_ev["data"].get("info")
    if not info or not (FACTORY / info).exists():
        return None
    return json.loads((FACTORY / info).read_text()).get("language")


def _ref_video(ref: str) -> tuple[dict[str, Any], list[dict], Path, Path]:
    """Событие рефа, его разборы, файл видео и папка разбора (своя у каждого видео)."""
    found = E.find(("reference.added", "analysis.done"), ref)
    ref_ev = next((e for e in found if e["type"] == "reference.added"), None)
    if not ref_ev:
        raise AnalyzeError(f"в Базе нет референса {ref} (сначала tools/factory fetch или импорт)")
    video = FACTORY / ref_ev["data"]["path"]
    if not video.exists():
        raise AnalyzeError(f"нет файла {video}")
    return ref_ev, found, video, video.parent / "analysis" / video.stem


def read_ref(ref: str, *, force: bool = False) -> dict[str, Any]:
    """Читалка (architecture/reader-v0.1.md): подписи, текст в кадре, лица, удары звука по времени → reading.json + Базу."""
    from . import reading
    _, found, video, out = _ref_video(ref)
    if not force and any(e["type"] == "analysis.done" and e["data"]["kind"] == "reading" for e in found):
        return {"ref": ref, "skipped": "чтение уже есть (--force — заново)"}
    out.mkdir(parents=True, exist_ok=True)
    cuts = [float(x) for x in (out / "cuts.txt").read_text().split()] if (out / "cuts.txt").exists() else []
    try:
        r = reading.read(video, cuts)
    except reading.ReadError as e:
        raise AnalyzeError(f"читалка: {e}") from e
    (out / "reading.json").write_text(json.dumps(r, ensure_ascii=False))
    make = _maker("script:factory analyze read")
    ev = make("analysis.done", ref, {"kind": "reading", "data_path": rel(out / "reading.json"), "numbers": r["numbers"]}, "reading")
    _replace_previous(ref, [ev], make)  # повтор исправляет прежнее чтение (supersedes)
    written, _ = E.append_many([ev])
    return {"ref": ref, "folder": rel(out), "numbers": r["numbers"], "events": [e["id"] for e in written]}


def analyze_ref(ref: str, *, lang: str | None = None, force: bool = False) -> dict[str, Any]:
    ref_ev, found, video, out = _ref_video(ref)
    if not force and any(e["type"] == "analysis.done" and e["data"]["kind"] == "moodboard" for e in found):
        return {"ref": ref, "skipped": "разбор уже есть (--force — заново)"}
    out.mkdir(parents=True, exist_ok=True)
    tag = slug(ref.split(":", 1)[1], 60)
    make = _maker("script:factory analyze ref")
    evs: list[dict] = []

    from .reading import duration_of
    long = duration_of(video) > LONG_VIDEO_S  # по файлу, как мудборд и читалка (они выбирают режим сами); здесь — расшифровка
    _py([str(FACTORY / "tools" / "moodboard.py"), str(video), str(out)], cwd=FACTORY)
    mb = json.loads((out / "moodboard.json").read_text())
    (out / "cuts.txt").write_text("".join(f"{c}\n" for c in mb["cuts"]))
    camera: list[dict] = []
    try:
        _py([str(SCRIPTS / "camera_motion.py"), str(video), str(out / "cuts.txt"), str(out / "camera.json")])
        camera = json.loads((out / "camera.json").read_text())
        evs.append(make("analysis.done", ref, {"kind": "camera", "data_path": rel(out / "camera.json"),
                                               "classes": sorted({c["class"] for c in camera})}, "camera"))
    except AnalyzeError as e:
        evs.append(make("job.failed", f"job:camera-{tag}", {"step": "analyze camera", "error": str(e)}, "camera-failed"))
    evs = [*moodboard_events(out, ref, tag, make, camera), *evs]
    retracts = _replace_previous(ref, evs, make) if force else []
    written, _ = E.append_many([*evs, *retracts])  # готовое — сразу в Базу

    lang = lang or _info_lang(ref_ev)
    transcript, tdata = None, {}
    # свои/авто субтитры YouTube: русские раньше английских, оригинальные раньше переведённых
    subs = sorted(video.parent.glob("subs.*.vtt"), key=lambda f: (not f.name.split(".")[1].startswith("ru"), "-orig" not in f.name))
    if long and subs:  # длинное: GigaAM на 8 ГБ не тянет, субтитры площадки бесплатны
        transcript = rel(subs[0])
        tdata = {"source": "youtube-subs", "lang": subs[0].name.split(".")[1].removesuffix("-orig")}
    elif lang == "ru" and not long:  # GigaAM знает только русский; её сбой не теряет мудборд и камеру
        _py([str(SCRIPTS / "gigaam_transcribe.py"), str(video), str(out / "words.json")])
        transcript, tdata = rel(out / "words.json"), {"lang": "ru"}
    if transcript:
        tev = make("analysis.done", ref, {"kind": "transcript", "data_path": transcript, **tdata}, "transcript")
        if force:
            _replace_previous(ref, [tev], make)
        tw, _ = E.append_many([tev])
        written += tw
    try:  # читалка после мудборда (ей нужны склейки); её сбой не теряет остальной разбор
        reading_numbers = read_ref(ref, force=True)["numbers"]
    except AnalyzeError as e:
        reading_numbers = {"ошибка": str(e)}
    return {"ref": ref, "folder": rel(out), "shots": mb["shots"], "avg_shot": mb.get("avg_shot"), "reading": reading_numbers,
            "camera": dict(Counter(c["class"] for c in camera)),
            "transcript": transcript or ("нет (длинное видео без субтитров YouTube)" if long else
                                         f"нет (язык: {lang or 'не известен'}; GigaAM — только русский)"),
            "events": [e["id"] for e in written]}


def analyze_footage(src: str, project: str) -> dict[str, Any]:
    """tools/footage.py → projects/<проект>/footage/ + событие footage.analyzed и листы в Базу."""
    out = PROJECTS / project / "footage"
    r = _py([str(FACTORY / "tools" / "footage.py"), src, str(out)], cwd=FACTORY)
    ev = footage_event(out, project, _maker("script:factory footage"), f"sheets/footage-{project}/{datetime.now():%Y%m%d-%H%M}")
    E.append(ev)
    return {"report": r.stdout.strip(), "folder": rel(out), "event": ev["id"], "sheets": ev["data"]["sheets"]}
