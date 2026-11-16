"""Уникализация (research/2026-11-13-уникализация.md, карточка t-uniq): 1 ролик → 3 версии под Instagram / TikTok / Shorts через props композиции Etot-Clip.

Запуск:  python3 tools/uniq_variants.py <папка clip-inserts> [--render]
Рычаги (не обход детектора, а адаптация под площадку): свой хук-заголовок первых 3–4 с, шрифт и высота подписей (зона интерфейса
площадки), фон подписи, наезды камеры в разных местах. Не используем: зеркало, скорость, шум, смену хэша — слабо и подозрительно.
Хуки на площадку берутся из knowledge/uniq.json → hooks[<ролик>] (пишет Claude по смыслу ролика), иначе — оригинальный заголовок.
Выход: props-uniq-<площадка>.json, с --render — ~/Movies/Ролики/ЧЕРНОВИКИ/уникализация/<ролик>-<площадка>.mp4 и запись в knowledge/uniq.json.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "engine/remotion/scripts"))
from paths import RENDERS  # noqa: E402  пути только из paths.py
CI = HOME / "projects/dadaria-reels/media/clip-inserts"
REM = HOME / "engine/remotion"
OUT = RENDERS / "ЧЕРНОВИКИ/уникализация"
DATA = HOME / "knowledge/uniq.json"

# профиль площадки: подписи выше нижнего интерфейса (у TikTok он выше всех), свой шрифт и ритм наездов
PROFILES = {
    "instagram": {"name": "Instagram Reels", "keep": True},
    "tiktok": {"name": "TikTok", "capFont": "inter", "capY": 0.6, "capBack": "dark", "zoom_every": 9.0, "zoom_from": 4.5, "scale": 1.07},
    "shorts": {"name": "YouTube Shorts", "capFont": "playfair", "capY": 0.66, "capBack": "blur", "zoom_every": 11.0, "zoom_from": 8.0, "scale": 1.05},
}


def zooms(dur: float, every: float, start: float, scale: float) -> list[dict]:
    out, t = [], start
    while t + 2.5 < dur - 3:
        out.append({"from": round(t, 2), "to": round(t + 2.5, 2), "scale": scale})
        t += every
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("name")
    ap.add_argument("--render", action="store_true")
    a = ap.parse_args()
    d = CI / a.name / "01"
    base = json.loads((d / "props.json").read_text())
    data = json.loads(DATA.read_text()) if DATA.is_file() else {"hooks": {}, "videos": {}}
    hooks = data.get("hooks", {}).get(a.name, {})
    rec = {"made": datetime.now().isoformat(timespec="minutes"), "variants": {}}
    OUT.mkdir(parents=True, exist_ok=True)
    for pid, pr in PROFILES.items():
        props = json.loads(json.dumps(base))
        plan = props["plan"]
        changed = []
        if not pr.get("keep"):
            for k in ("capFont", "capY", "capBack"):
                plan[k] = pr[k]
                changed.append(f"{k}={pr[k]}")
            plan["capYIns"] = pr["capY"]
            plan["zooms"] = zooms(plan["duration"], pr["zoom_every"], pr["zoom_from"], pr["scale"])
            changed.append(f"наездов {len(plan['zooms'])}")
            if pid in hooks and plan.get("title"):
                plan["title"] = {**plan["title"], **hooks[pid]}
                changed.append(f"хук «{hooks[pid]['text']}»")
        f = d / f"props-uniq-{pid}.json"
        f.write_text(json.dumps(props, ensure_ascii=False))
        out = OUT / f"{a.name}-{pid}.mp4"
        rec["variants"][pid] = {"platform": pr["name"], "changed": changed or ["оригинал"], "file": str(out), "title": plan.get("title", {}).get("text")}
        print(pid, "·", "; ".join(changed) or "оригинал")
        final = RENDERS / f"ЧИСТОВЫЕ/{a.name}.mp4"
        if a.render and pr.get("keep") and final.is_file():
            rec["variants"][pid]["file"] = str(final)  # оригинал = готовый чистовик, не рендерим заново
            print("  → оригинал:", final.name)
        elif a.render:
            r = subprocess.run(["npx", "remotion", "render", "Etot-Clip", str(out), f"--props={f}", "--concurrency=2", "--port=3410",
                                "--crf=23", "--timeout=600000"], cwd=REM, capture_output=True, text=True)
            if r.returncode:
                print(r.stderr[-800:])
                return 1
            print("  →", out.name)
    data.setdefault("videos", {})[a.name] = rec
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
