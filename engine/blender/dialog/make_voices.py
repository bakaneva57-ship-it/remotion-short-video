"""Озвучка реплик из script.json голосами Fish Audio (S2-Pro) с разметкой акцентов + проверка распознаванием GigaAM.
Платный вызов (доли цента), запускать только с согласия пользователя. Ключ: .env проекта (FISH_AUDIO_API_KEY).
Запуск (из engine/remotion): python3 ../blender/dialog/make_voices.py [--only 7_woman,8_man] [--no-markup]
--no-markup озвучивает чистый text без разметки (для сравнения)."""
import difflib, json, os, re, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "remotion"))  # engine/remotion: .venv и scripts
key = next(l.split("=", 1)[1].strip() for l in open(os.path.join(ROOT, ".env"), encoding="utf-8").read().splitlines() if l.startswith("FISH_AUDIO_API_KEY="))
cfg = json.load(open(os.path.join(HERE, "script.json"), encoding="utf-8"))
only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
markup = "--no-markup" not in sys.argv
tmp = tempfile.mkdtemp()
norm = lambda t: re.sub(r"[^а-яa-z ]", "", t.lower().replace("ё", "е").replace("-", " ")).split()
fix = lambda ws: [("клод" if w.startswith(("клод", "клад", "плод")) else w) for w in ws]


def tts(text, voice, path):
    req = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps({"text": text, "reference_id": voice, "format": "mp3", "normalize": True, "latency": "normal"}).encode(),
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json", "model": cfg["model"]})
    open(path, "wb").write(urllib.request.urlopen(req, timeout=120).read())


def asr(mp3):
    wav, js = os.path.join(tmp, "c.wav"), os.path.join(tmp, "c.json")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", "16000", wav], check=True)
    subprocess.run([os.path.join(ROOT, ".venv/bin/python"), os.path.join(ROOT, "scripts/gigaam_transcribe.py"), wav, js], capture_output=True, cwd=ROOT)
    return " ".join(w["text"].strip() for w in json.load(open(js, encoding="utf-8")))


for ln in cfg["lines"]:
    if only and ln["name"] not in only:
        continue
    best = None
    for attempt in range(3):
        mp3 = os.path.join(HERE, "аудио", ln["name"] + ".mp3")
        tts(ln["speak"] if markup else ln["text"], cfg["voices"][ln["who"]], mp3)
        got = asr(mp3)
        score = difflib.SequenceMatcher(None, fix(norm(ln["text"])), fix(norm(got))).ratio()
        if best is None or score > best[0]:
            best = (score, got, open(mp3, "rb").read())
        if score >= 0.85:
            break
    open(os.path.join(HERE, "аудио", ln["name"] + ".mp3"), "wb").write(best[2])
    print(f"{ln['name']:8} совпадение {best[0]:.2f}, попыток {attempt + 1} | {best[1]}")
