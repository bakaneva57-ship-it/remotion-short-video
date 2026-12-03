"""Уникализация (research/2026-11-23-уникализация-разбор.md): 1 ролик → 3 версии для Instagram с РАЗНЫМ хуком.

Запуск:
  python3 tools/uniq_variants.py <имя-ролика>            — создать props-uniq-v1/v2/v3.json
  python3 tools/uniq_variants.py <имя-ролика> --render   — собрать + рендер
  python3 tools/uniq_variants.py <имя-ролика> --cover    — извлечь обложки (кадр 1.5с) из готовых рендеров
  python3 tools/uniq_variants.py <имя-ролика> --ssim     — посчитать SSIM первых 3с между версиями

Три версии = три разных хука (первые 3 с) для одной площадки (Instagram):
  v1 — оригинальный хук, serif, montserrat, capY=0.73
  v2 — другой угол / другая формулировка, serif-center, inter, capY=0.65
  v3 — провокация / вопрос, plain title animation, playfair, capY=0.69

Хуки и подписи для поста хранятся в knowledge/uniq.json → hooks[<ролик>] → {v1,v2,v3,caption_v1,caption_v2,caption_v3}.
Если хука нет — v1 берёт оригинальный title, v2/v3 получают заглушки и помечаются [NEEDS HOOK].

НЕ используем: зеркало, скорость, шум, смену хэша — хеш их игнорирует (§5 research).
Выход:  props-uniq-v1/v2/v3.json в папке clip-inserts/<ролик>/01/
        ~/Movies/Ролики/ЧЕРНОВИКИ/уникализация/<ролик>-v1/v2/v3.mp4  (с --render)
        ~/Movies/Ролики/ЧЕРНОВИКИ/уникализация/<ролик>-v1/v2/v3-cover.jpg (с --cover)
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

# Три хуковых профиля: максимально разные первые 3 секунды при одинаковой площадке
VARIANTS: dict[str, dict] = {
    "v1": {
        "label": "Версия 1 (оригинальный хук, serif)",
        "hook_style": "serif",           # SerifTitle — боковой, Playfair
        "capFont": "montserrat",
        "capY": 0.73,
        "capBack": "blur",
        "zoom_every": 11.0, "zoom_from": 5.0, "scale": 1.06,
    },
    "v2": {
        "label": "Версия 2 (другой угол, serif-center)",
        "hook_style": "serif-center",    # SerifCenterTitle — по центру
        "capFont": "inter",
        "capY": 0.65,
        "capBack": "dark",
        "zoom_every": 8.5, "zoom_from": 3.5, "scale": 1.07,
    },
    "v3": {
        "label": "Версия 3 (провокация, plain animation)",
        "hook_style": None,              # Title — анимированный plain (нет style в JSON)
        "capFont": "playfair",
        "capY": 0.69,
        "capBack": "blur",
        "zoom_every": 13.0, "zoom_from": 7.0, "scale": 1.05,
    },
}


def zooms(dur: float, every: float, start: float, scale: float) -> list[dict]:
    out, t = [], start
    while t + 2.5 < dur - 3:
        out.append({"from": round(t, 2), "to": round(t + 2.5, 2), "scale": scale})
        t += every
    return out


def ssim_first3(orig: Path, variant: Path) -> float | None:
    """Возвращает SSIM первых 3 с или None при ошибке."""
    if not orig.is_file() or not variant.is_file():
        return None
    r = subprocess.run(
        ["ffmpeg", "-y",
         "-i", str(orig), "-i", str(variant),
         "-lavfi", "[0:v]trim=0:3,fps=2,scale=160:284[a];[1:v]trim=0:3,fps=2,scale=160:284[b];[a][b]ssim",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    for line in (r.stdout + r.stderr).splitlines():
        if "All:" in line:
            # "All:0.986865"
            part = [x for x in line.split() if x.startswith("All:")]
            if part:
                return float(part[-1].split(":")[1])
    return None


def extract_cover(video: Path, out_jpg: Path, t: float = 1.5) -> bool:
    """Извлечь обложку-кадр из видео в момент t секунд."""
    r = subprocess.run(
        ["ffmpeg", "-y", "-ss", str(t), "-i", str(video),
         "-vframes", "1", "-q:v", "2", str(out_jpg)],
        capture_output=True,
    )
    return r.returncode == 0 and out_jpg.is_file()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("name", help="имя ролика (папка в clip-inserts, напр. yuj1)")
    ap.add_argument("--render", action="store_true", help="рендерить после создания props")
    ap.add_argument("--cover", action="store_true", help="извлечь обложки из готовых рендеров")
    ap.add_argument("--ssim", action="store_true", help="посчитать SSIM первых 3с")
    a = ap.parse_args()

    clip_dir = CI / a.name / "01"
    if not clip_dir.is_dir():
        print(f"Ошибка: папка {clip_dir} не найдена")
        return 1

    base = json.loads((clip_dir / "props.json").read_text())
    data = json.loads(DATA.read_text()) if DATA.is_file() else {"hooks": {}, "videos": {}}
    hooks = data.get("hooks", {}).get(a.name, {})
    orig_title = base["plan"].get("title", {})

    OUT.mkdir(parents=True, exist_ok=True)
    rec: dict = {"made": datetime.now().isoformat(timespec="minutes"), "variants": {}}
    missing_hooks: list[str] = []

    for vid, vp in VARIANTS.items():
        props = json.loads(json.dumps(base))
        plan = props["plan"]
        changed: list[str] = []

        # 1. Caption styling — разные для каждой версии
        plan["capFont"] = vp["capFont"]
        plan["capY"] = vp["capY"]
        plan["capYIns"] = vp["capY"]
        plan["capBack"] = vp["capBack"]
        changed += [f"capFont={vp['capFont']}", f"capY={vp['capY']}", f"capBack={vp['capBack']}"]

        # 2. Zooms — другой ритм наездов
        plan["zooms"] = zooms(plan["duration"], vp["zoom_every"], vp["zoom_from"], vp["scale"])
        changed.append(f"наездов {len(plan['zooms'])}")

        # 3. Hook title — самое важное: разные первые 3 с
        hook_data = hooks.get(vid)
        if hook_data and orig_title:
            new_title = {**orig_title}
            new_title["text"] = hook_data["text"]
            new_title["sub"] = hook_data.get("sub", orig_title.get("sub", ""))
            if vp["hook_style"] is None:
                # plain animation: убираем style из title
                new_title.pop("style", None)
            else:
                new_title["style"] = vp["hook_style"]
            plan["title"] = new_title
            changed.append(f"хук «{hook_data['text']}»")
        elif vid == "v1":
            # v1 = оригинальный хук, только стиль может остаться
            if orig_title and vp["hook_style"]:
                plan["title"] = {**orig_title, "style": vp["hook_style"]}
            changed.append("хук оригинальный")
        else:
            # v2/v3 без хука — заглушка
            if orig_title:
                placeholder = {**orig_title}
                if vp["hook_style"] is None:
                    placeholder.pop("style", None)
                else:
                    placeholder["style"] = vp["hook_style"]
                plan["title"] = placeholder
            missing_hooks.append(vid)
            changed.append("[NEEDS HOOK — добавить в uniq.json]")

        # 4. Post caption suggestion
        caption = hooks.get(f"caption_{vid}", "")

        # Сохранить props
        props_file = clip_dir / f"props-uniq-{vid}.json"
        props_file.write_text(json.dumps(props, ensure_ascii=False))
        out_mp4 = OUT / f"{a.name}-{vid}.mp4"
        rec["variants"][vid] = {
            "platform": vp["label"],   # UI Studio читает "platform" как имя варианта
            "changed": changed,
            "file": str(out_mp4),
            "title": plan.get("title", {}).get("text"),
            "post_caption": caption,
        }
        print(f"{vid} · {'; '.join(changed)}")
        if caption:
            print(f"  подпись: {caption[:80]}{'…' if len(caption) > 80 else ''}")

        # 5. Рендер
        if a.render:
            print(f"  → рендер {out_mp4.name}…")
            r = subprocess.run(
                ["npx", "remotion", "render", "Etot-Clip", str(out_mp4),
                 f"--props={props_file}", "--concurrency=2", "--port=3410",
                 "--crf=23", "--timeout=600000"],
                cwd=REM, capture_output=True, text=True,
            )
            if r.returncode:
                print(r.stderr[-800:])
                return 1
            print(f"  ✓ {out_mp4.name}")

        # 6. Обложка из первых 3 с
        if a.cover and out_mp4.is_file():
            cover = OUT / f"{a.name}-{vid}-cover.jpg"
            ok = extract_cover(out_mp4, cover)
            if ok:
                rec["variants"][vid]["cover"] = str(cover)
                print(f"  обложка → {cover.name}")
            else:
                print(f"  обложка: не удалось извлечь из {out_mp4.name}")

    # 7. SSIM между оригиналом и версиями
    if a.ssim:
        orig_mp4 = RENDERS / f"ЧИСТОВЫЕ/{a.name}.mp4"
        # Поиск оригинала по частичному имени (имя может содержать кириллический суффикс)
        if not orig_mp4.is_file():
            candidates = list((RENDERS / "ЧИСТОВЫЕ").glob(f"{a.name}-*.mp4")) + \
                         list((RENDERS / "ЧИСТОВЫЕ").glob(f"{a.name}*.mp4"))
            orig_mp4 = next((p for p in candidates if "-u" not in p.stem and "-v" not in p.stem[-3:]), None) or (candidates[0] if candidates else None)
        print("\nSSIM первых 3 с (цель: < 0.90 для надёжной уникализации):")
        for vid in VARIANTS:
            vf = OUT / f"{a.name}-{vid}.mp4"
            if orig_mp4 and orig_mp4.is_file():
                s = ssim_first3(orig_mp4, vf)
                flag = "✓" if s is not None and s < 0.90 else "✗ СЛИШКОМ ПОХОЖЕ"
                print(f"  {vid}: {s:.3f} ({s*100:.1f}%) {flag}" if s is not None else f"  {vid}: нет файла")
            else:
                print(f"  {vid}: оригинал не найден ({orig_mp4})")

    if missing_hooks:
        print(f"\n⚠ Добавь хуки для {', '.join(missing_hooks)} в knowledge/uniq.json → hooks['{a.name}']")
        print("  Поля: v2.text, v2.sub, v3.text, v3.sub, caption_v1, caption_v2, caption_v3")

    data.setdefault("videos", {})[a.name] = rec
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
