"""Скачивает CC0-текстуры Poly Haven (без ключа) в ~/Movies/vibe-work/assets/polyhaven/<id>/.
Запуск: python3 get_polyhaven.py id1 id2 ..."""
import json, os, sys, urllib.request
OUT = os.path.expanduser("~/Movies/vibe-work/assets/polyhaven")
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "vibe/1.0"}), timeout=120).read()
for tid in sys.argv[1:]:
    files = json.loads(get(f"https://api.polyhaven.com/files/{tid}"))
    for m in ("Diffuse", "Rough", "nor_gl"):
        if m not in files: continue
        info = files[m]["1k"]; fmt = "jpg" if "jpg" in info else next(iter(info))
        p = os.path.join(OUT, tid, f"{m}.{fmt}"); os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(p): open(p, "wb").write(get(info[fmt]["url"]))
        print("ok", tid, m)
