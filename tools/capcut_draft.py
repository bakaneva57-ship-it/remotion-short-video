#!/usr/bin/env python3
"""Проба CapCut (research/2026-11-14-capcut.md): план ролика plan.json → черновик CapCut (видео, подписи, заголовок, наклейки) через pyCapCut.
Запуск: engine/capcut/.venv/bin/python tools/capcut_draft.py <имя ролика> [--to 30]   (окружение: engine/capcut/.venv, пакет pycapcut)
Черновик: ~/Movies/Ролики/ЧЕРНОВИКИ/capcut/<имя>/; если CapCut уже открывали — копия в его папку черновиков. Экспорт — руками в CapCut."""
from __future__ import annotations
import argparse
import json
import shutil
import sys
from pathlib import Path

import pycapcut as cc
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine/remotion/scripts"))
from paths import ENGINE, HOME, PROJECTS, RENDERS  # noqa: E402

CLIPS = PROJECTS / "dadaria-reels/media/clip-inserts"
PUBLIC = ENGINE / "public"
STAGE = RENDERS / "ЧЕРНОВИКИ/capcut"  # внутри ~/Movies: CapCut из App Store в «песочнице» и читает только Movies
CAPCUT_DRAFTS = HOME / "Movies/CapCut/User Data/Projects/com.lveditor.draft"  # появляется после первого запуска CapCut
W, H = 1080, 1920


def tr(a: float, b: float) -> cc.Timerange:
    return cc.Timerange(int(a * 1e6), max(int((b - a) * 1e6), 100_000))


def at(cx: float, cy: float, scale: float = 1.0) -> cc.ClipSettings:
    """Центр в долях кадра (0…1, от левого верхнего угла) → сдвиг CapCut (в половинах холста, вверх — плюс)."""
    return cc.ClipSettings(scale_x=scale, scale_y=scale, transform_x=(cx - 0.5) * 2, transform_y=-(cy - 0.5) * 2)


def lanes(items: list[dict]) -> list[list[dict]]:
    """Отрезки, которые пересекаются по времени, разложить по дорожкам: на одной дорожке CapCut наложений нет."""
    out: list[list[dict]] = []
    for it in sorted(items, key=lambda i: i["from"]):
        for lane in out:
            if lane[-1]["to"] <= it["from"]:
                lane.append(it)
                break
        else:
            out.append([it])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("name", help="имя ролика (папка clip-inserts/<имя>/01)")
    ap.add_argument("--to", type=float, help="только первые N секунд (проба)")
    a = ap.parse_args()
    plan = json.loads((CLIPS / a.name / "01/plan.json").read_text(encoding="utf-8"))
    end = min(a.to or plan["duration"], plan["duration"])
    base = RENDERS / f"ЧЕРНОВИКИ/нарезка/нарезка-{a.name.lower()}-01-вариант-Б-без-пауз.mp4"  # основа без подписей и наклеек
    if not base.is_file():
        sys.exit(f"нет основы {base}")
    draft_name = f"завод-{a.name}"
    media = STAGE / "media" / a.name
    media.mkdir(parents=True, exist_ok=True)
    script = cc.DraftFolder(str(STAGE)).create_draft(draft_name, W, H, fps=30, allow_replace=True)

    script.add_track(cc.TrackType.video, "основа")
    script.add_segment(cc.VideoSegment(str(base), tr(0, end), source_timerange=tr(0, end)), "основа")

    stickers = [s for s in plan.get("stickers", []) if s["from"] < end and not s.get("video")]
    for n, lane in enumerate(lanes(stickers)):
        track = f"наклейки-{n + 1}"
        script.add_track(cc.TrackType.video, track, relative_index=n + 1)
        for s in lane:
            src = PUBLIC / s["src"]
            dst = media / src.name
            if not dst.is_file():
                shutil.copy2(src, dst)
            iw, ih = Image.open(dst).size
            fit_w = min(1.0, (iw / ih) / (W / H))  # ширина картинки в долях кадра при масштабе 1 (CapCut вписывает целиком)
            scale = s["w"] / fit_w
            h_share = s["w"] * W / (iw / ih) / H
            seg = cc.VideoSegment(str(dst), tr(s["from"], min(s["to"], end)),
                                  clip_settings=at(s["x"] + s["w"] / 2, s["y"] + h_share / 2, scale))
            script.add_segment(seg, track)

    script.add_track(cc.TrackType.text, "подписи", relative_index=10)
    last = 0.0
    for c in plan.get("captions", []):
        if c["from"] >= end:
            break
        text = " ".join(x for x in (c.get("small"), c.get("big")) if x).strip()
        if not text:
            continue
        f, t = max(c["from"], last), min(c["to"], end)
        if t - f < 0.1:
            continue
        last = t
        script.add_segment(cc.TextSegment(text, tr(f, t), style=cc.TextStyle(size=11, bold=True, align=1, auto_wrapping=True),
                                          clip_settings=at(0.5, plan.get("capY", 0.7))), "подписи")

    title = plan.get("title") or {}
    if title.get("text"):
        script.add_track(cc.TrackType.text, "заголовок", relative_index=11)
        script.add_segment(cc.TextSegment(title["text"].replace("*", ""), tr(0, min(title.get("to", 3.8), end)),
                                          style=cc.TextStyle(size=15, bold=True, align=1, auto_wrapping=True),
                                          clip_settings=at(0.5, 0.22)), "заголовок")
    script.save()
    made = STAGE / draft_name
    # CapCut на Mac читает draft_info.json (на Windows — draft_content.json): без него проект виден в списке, но не открывается (14.11)
    shutil.copy2(made / "draft_content.json", made / "draft_info.json")
    print(f"черновик: {made}  ({end:.1f} с, наклеек {len(stickers)}, подписей до {last:.1f} с)")
    if CAPCUT_DRAFTS.is_dir():
        dst = CAPCUT_DRAFTS / draft_name
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(made, dst)
        print(f"скопирован в CapCut: {dst} — открыть CapCut → «{draft_name}»")
    else:
        print("папки черновиков CapCut ещё нет: CapCut ни разу не открывали. Открыть CapCut один раз и запустить команду снова.")


if __name__ == "__main__":
    main()
