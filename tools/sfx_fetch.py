"""Скачать бесплатные звуки Mixkit по темам в library/sfx/<тема>/ и tags.json (python3 tools/sfx_fetch.py [по сколько])."""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "library/sfx"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 4
# тема завода -> страницы Mixkit
MAP = {"hit": ["hit"], "whoosh": ["whoosh"], "transition": ["transition"], "gong": ["gong"], "crowd": ["crowd"], "boxing": ["boxing"], "magic": ["magic"], "alert": ["alert"]}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 content-factory"}), timeout=60).read()


tf = LIB / "tags.json"
tags = json.loads(tf.read_text()) if tf.is_file() else {}
for tag, pages in MAP.items():
    got = 0
    for pg in pages:
        try:
            h = get(f"https://mixkit.co/free-sound-effects/{pg}/").decode()
        except Exception as e:  # noqa: BLE001
            print(tag, "нет страницы", e)
            continue
        items = re.findall(r'sfx/(\d+)/\d+-preview\.mp3".*?item-grid-card__title">\s*(.*?)\s*</h2>', h, re.S)
        for i, title in items:
            if got >= N:
                break
            key = f"sfx-{i}"
            if key in tags:
                continue
            d = LIB / tag
            d.mkdir(exist_ok=True)
            (d / f"{key}.mp3").write_bytes(get(f"https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3"))
            tags[key] = {"tag": tag, "title": html.unescape(title), "license": "Mixkit Free License", "date": "2026-11-10"}
            got += 1
    print(tag, got)
tf.write_text(json.dumps(tags, ensure_ascii=False, indent=1))
