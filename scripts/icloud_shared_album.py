"""Скачивание общего альбома iCloud по публичной ссылке (без входа в аккаунт).

    .venv/bin/python -I scripts/icloud_shared_album.py "<ссылка https://www.icloud.com/sharedalbum/#TOKEN>" <папка_вывода> [--list]

Берёт самый большой доступный файл каждого элемента. ВАЖНО: общие альбомы отдают уменьшенные копии (фото до ~2049 px,
видео пережато), оригиналы так не достать. Для исходников под монтаж: AirDrop, iCloud Drive или экспорт из «Фото».
Неофициальный интерфейс iCloud: может перестать работать. Токен ссылки = доступ к альбому, не публиковать.
"""
import json, subprocess, sys, urllib.parse
from pathlib import Path

CS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

def b62(s):
    n = 0
    for c in s:
        n = n * 62 + CS.index(c)
    return n

def post(host, token, path, body):
    r = subprocess.run(["curl", "-s", "-m", "60", "-X", "POST", "-H", "Content-Type: application/json",
                        "-d", json.dumps(body), f"https://{host}/{token}/sharedstreams/{path}"], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

link, out = sys.argv[1], Path(sys.argv[2])
token = urllib.parse.urlparse(link).fragment or link
part = b62(token[1]) if token[0] == "A" else b62(token[1:3])
host = f"p{part:02d}-sharedstreams.icloud.com"
stream = post(host, token, "webstream", {"streamCtag": None})
photos = stream["photos"]
print(f"альбом «{stream['streamName']}»: {len(photos)} элементов")
if "--list" in sys.argv:
    for p in photos:
        print(p["photoGuid"], p.get("mediaAssetType", "photo"), p["dateCreated"], {k: int(v["fileSize"]) // 1000 for k, v in p["derivatives"].items()}, "КБ")
    sys.exit(0)
out.mkdir(parents=True, exist_ok=True)
urls = post(host, token, "webasseturls", {"photoGuids": [p["photoGuid"] for p in photos]})["items"]
for p in photos:
    cs, d = max(((k, v) for k, v in p["derivatives"].items()), key=lambda kv: int(kv[1]["fileSize"]))
    u = urls[d["checksum"]]
    name = Path(urllib.parse.urlparse(u["url_path"]).path).name
    subprocess.run(["curl", "-s", "-m", "600", "-o", str(out / name), f"https://{u['url_location']}{u['url_path']}"], check=True)
    print("скачано", name, int(d["fileSize"]) // 1000, "КБ")
