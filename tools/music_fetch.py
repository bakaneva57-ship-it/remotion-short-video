"""Скачать бесплатную музыку Mixkit по настроениям в library/music/<тег>/ и дописать library/music/tags.json (python3 tools/music_fetch.py [по сколько на тег])."""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "library/music"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
# тег завода -> страницы Mixkit (mood/ или genre/)
MAP = {"war": ["mood/epic", "mood/dark"], "solemn": ["mood/dramatic"], "sad": ["mood/sad"], "warm": ["mood/happy"], "bold": ["hip-hop"], "calm": ["ambient"], "uplift": ["mood/uplifting"]}


def get(u: str) -> bytes:
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 content-factory"}), timeout=60).read()


tags_f = LIB / "tags.json"
tags = json.loads(tags_f.read_text()) if tags_f.is_file() else {}
for tag, pages in MAP.items():
    got = 0
    for pg in pages:
        h = get(f"https://mixkit.co/free-stock-music/{pg}/").decode()
        items = re.findall(r'preview-url-value="https://assets.mixkit.co/music/(\d+)/\d+\.mp3".*?item-grid-card__title">\s*(.*?)\s*</h2>.*?by ([^<]*?)\s*</p>', h, re.S)
        for i, title, author in items:
            if got >= N:
                break
            key = f"mixkit-{i}"
            if key in tags:
                continue
            d = LIB / tag
            d.mkdir(exist_ok=True)
            (d / f"{key}.mp3").write_bytes(get(f"https://assets.mixkit.co/music/{i}/{i}.mp3"))
            tags[key] = {"tag": tag, "title": html.unescape(title), "author": author, "source": f"https://mixkit.co/free-music/ (id {i}), страница {pg}", "license": "Mixkit Free License", "date": "2026-11-10"}
            got += 1
    print(tag, got)
tags_f.write_text(json.dumps(tags, ensure_ascii=False, indent=1))
