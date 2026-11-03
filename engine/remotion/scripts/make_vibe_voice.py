"""Озвучка ролика Vibe: Fish S2-Pro, голос «Игривая Женщина», разметка эмоций, скорость, проверка GigaAM.
Запуск: python3 scripts/make_vibe_voice.py <lines.tsv> <out_dir> [speed]
Ключ: переменная FISH_AUDIO_API_KEY (если ключ дали в чате, не сохранять), иначе из .env."""
import json, os, re, subprocess, sys, urllib.request, difflib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = os.environ.get("FISH_AUDIO_API_KEY") or next(l.split("=", 1)[1].strip().strip('"\'') for l in open(os.path.join(ROOT, ".env")).read().splitlines() if l.startswith("FISH_AUDIO_API_KEY="))
VOICE = os.environ.get("VIBE_VOICE", "323c259514524ed5ad323726d1931273")
src, out = sys.argv[1], sys.argv[2]
speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
os.makedirs(out, exist_ok=True)
norm = lambda t: re.sub(r"[^а-яa-z ]", "", t.lower().replace("\u0301", "").replace("ё", "е").replace("-", " ")).split()
for row in open(src, encoding="utf-8").read().strip().splitlines():
    name, text, speak = row.split("\t")
    best = None
    for attempt in range(int(os.environ.get("VIBE_TRIES", "3"))):
        body = json.dumps({"text": speak, "reference_id": VOICE, "format": "mp3", "prosody": {"speed": speed}}).encode()
        req = urllib.request.Request("https://api.fish.audio/v1/tts", data=body, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json", "model": "s2-pro"})
        data = urllib.request.urlopen(req, timeout=120).read()
        mp3 = os.path.join(out, name + ".mp3"); open(mp3, "wb").write(data)
        wav, js = mp3[:-4] + ".wav", mp3[:-4] + ".json"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", "16000", wav], check=True)
        subprocess.run([os.path.join(ROOT, ".venv/bin/python"), os.path.join(ROOT, "scripts/gigaam_transcribe.py"), wav, js], capture_output=True, cwd=ROOT)
        got = " ".join(w["text"].strip() for w in json.load(open(js, encoding="utf-8")))
        score = difflib.SequenceMatcher(None, norm(text), norm(got)).ratio()
        if best is None or score > best[0]:
            best = (score, got, data)
        if score > 0.95 and attempt >= int(os.environ.get("VIBE_MIN_TRIES", "1")) - 1:
            break
    open(os.path.join(out, name + ".mp3"), "wb").write(best[2])
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(out, name + ".mp3")], capture_output=True, text=True).stdout)
    print(f"{name} {dur:.2f}s совпадение {best[0]:.2f} | {best[1]}")
