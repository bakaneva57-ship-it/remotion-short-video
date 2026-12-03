#!/usr/bin/env python3
"""Проверка перед «готово» (21.11, её «да»): не верить на слово — проверить файл.
  python3 tools/verify_ready.py <файл.mp4 | папка-с-png> ...   — проверить результат
  python3 tools/verify_ready.py --finals                       — все чистовики в ЧИСТОВЫЕ (запускает диспетчер)
Видео: 1080×1920, есть звук, длина > 3 с. Карусель: PNG 1080 по ширине, от 2 до 20 слайдов.
Код выхода 1 и уведомление на телефон, если что-то не так."""
import json, os, subprocess, sys, glob

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine", "remotion", "scripts"))
from paths import FACTORY, RENDERS
FIN = os.path.join(str(RENDERS), "ЧИСТОВЫЕ")
SEEN = os.path.join(str(FACTORY), ".claude", "verify-seen.json")

def video(p):
    try:
        r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p],
                                      capture_output=True, text=True).stdout)
    except Exception:
        return "не читается"
    v = [s for s in r.get("streams", []) if s.get("codec_type") == "video"]
    a = [s for s in r.get("streams", []) if s.get("codec_type") == "audio"]
    d = float(r.get("format", {}).get("duration", 0))
    if not v: return "нет видео"
    w, h = v[0].get("width", 0), v[0].get("height", 0)
    bad = []
    if (w, h) != (1080, 1920): bad.append(f"разрешение {w}×{h}, нужно 1080×1920")
    if not a: bad.append("нет звука")
    if d < 3: bad.append(f"длина {d:.1f} с")
    # 25.11: в соцсети ушёл файл 3 Мбит/с из ЧИСТОВЫЕ — черновое качество. Чистовик ≥6 Мбит/с.
    br = int(v[0].get("bit_rate") or r.get("format", {}).get("bit_rate") or 0)
    if br and br < 6_000_000: bad.append(f"битрейт {br/1e6:.1f} Мбит/с — черновое качество, нужно ≥6")
    if d >= 3 and (b := blur(p, d)) > BLUR_MAX: bad.append(f"мыльная картинка (мутность {b:.1f} > {BLUR_MAX})")
    n = os.path.basename(p).lower()
    if any(k in n for k in ("черновик", "draft", "before-audio", "test", "старая")): bad.append("в имени файла пометка черновика/старой версии")
    return "; ".join(bad)

def blur(p, d):
    """27.11: битрейт не ловит мыло (пережатый черновик тоже 10 Мбит/с). Средняя мутность 5 кадров, ffmpeg blurdetect.
    Калибровка 27.11 по вышедшим: нормальные 4,8–9,7, «деньги заканчиваются» (мыло) 11,1."""
    vals = []
    for i in range(5):
        t = d * (i + 1) / 6
        out = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-vf", "blurdetect", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        for ln in out.splitlines():
            if "blur mean:" in ln: vals.append(float(ln.split("blur mean:")[1].split()[0]))
    return sum(vals) / len(vals) if vals else 0

BLUR_MAX = 10.5

def carousel(d):
    pngs = sorted(glob.glob(os.path.join(d, "*.png")))
    if not 2 <= len(pngs) <= 20: return f"слайдов {len(pngs)}"
    out = subprocess.run(["sips", "-g", "pixelWidth", pngs[0]], capture_output=True, text=True).stdout
    return "" if "1080" in out else "ширина слайда не 1080"

def check(p):
    if os.path.isdir(p): return carousel(p)
    if p.lower().endswith((".mp4", ".mov")): return video(p)
    return "" if os.path.exists(p) else "файла нет"

def main():
    finals = "--finals" in sys.argv
    paths = sorted(glob.glob(FIN + "/*.mp4")) if finals else [a for a in sys.argv[1:] if not a.startswith("--")]
    seen = json.load(open(SEEN)) if finals and os.path.exists(SEEN) else {}
    bad = []
    for p in paths:
        prob = check(p)
        print(("НЕ ГОТОВО  " if prob else "ок         ") + os.path.basename(p) + (f" — {prob}" if prob else ""))
        if prob and (not finals or seen.get(p) != os.path.getmtime(p)):
            bad.append(f"{os.path.basename(p)}: {prob}")
        if finals: seen[p] = os.path.getmtime(p)
    if finals: json.dump(seen, open(SEEN, "w"))
    if bad:
        here = os.path.dirname(os.path.abspath(__file__))
        subprocess.run([os.path.join(here, "notify_phone.sh"), f"Завод: не готово ({len(bad)})", "\n".join(bad[:5])])
        sys.exit(1)

main()
