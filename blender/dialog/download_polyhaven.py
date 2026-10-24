"""Скачивает бесплатные (CC0) ассеты Poly Haven через открытый API в assets/polyhaven/.
Ключ не нужен. Запуск: python3 download_polyhaven.py"""
import json
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "polyhaven")
RES = "1k"
TEXTURES = {  # id: какие карты
    "concrete_floor_worn_001": ("Diffuse", "Rough", "nor_gl"),   # пол
    "wood_table_001": ("Diffuse", "Rough", "nor_gl"),            # столешница
}
HDRIS = ["studio_small_03"]                                        # мягкий студийный свет для отражений


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "dialogue-pipeline/1.0"})
    return urllib.request.urlopen(req, timeout=120).read()


def save(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(get(url))
    print("ok", os.path.relpath(path, HERE), os.path.getsize(path) // 1024, "KB")


for tid, maps in TEXTURES.items():
    files = json.loads(get(f"https://api.polyhaven.com/files/{tid}"))
    for m in maps:
        info = files[m][RES]
        fmt = "jpg" if "jpg" in info else next(iter(info))
        save(info[fmt]["url"], os.path.join(OUT, tid, f"{m}.{fmt}"))
for hid in HDRIS:
    files = json.loads(get(f"https://api.polyhaven.com/files/{hid}"))
    save(files["hdri"][RES]["hdr"]["url"], os.path.join(OUT, hid, f"{hid}.hdr"))
