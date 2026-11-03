"""Скачивает мемный звук с myinstants.com, обрезает до 2 с и выравнивает до -18 LUFS (громкость в ролике 0,45).

Запуск:  python3 -I scripts/meme_sfx.py "sad violin" public/memes/sfx/04_hamster.mp3 [номер результата=0]
Подбор по названию: скрипт печатает первые результаты, чтобы заметить промах (например "aura" даёт португальские фразы,
"sus" первым выдаёт "BRUH"): тогда указать другой номер. На слух результат не проверяется, слушать самому.
"""

import html
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0"}
MAX_SEC = 2.0


def main(query: str, out: Path, index: int = 0) -> None:
    page = urllib.request.urlopen(
        urllib.request.Request("https://www.myinstants.com/en/search/?name=" + urllib.parse.quote_plus(query), headers=UA), timeout=20
    ).read().decode("utf8", "ignore")
    items = re.findall(r"play\('(/media/sounds/[^']+\.mp3)'.*?class=\"instant-link[^\"]*\"[^>]*>([^<]+)<", page, flags=re.S)
    print([html.unescape(t).strip()[:35] for _, t in items[:5]])
    raw = Path(tempfile.mkdtemp()) / "raw.mp3"
    raw.write_bytes(urllib.request.urlopen(urllib.request.Request("https://www.myinstants.com" + items[index][0], headers=UA), timeout=30).read())
    length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(raw)], capture_output=True, text=True, check=True).stdout)
    keep = min(MAX_SEC, length)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-t", str(keep), "-af", f"loudnorm=I=-18:TP=-2:LRA=7,afade=t=out:st={max(0, keep - 0.3)}:d=0.3", "-ar", "44100", "-ac", "2", str(out)],
        check=True,
    )


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0)
