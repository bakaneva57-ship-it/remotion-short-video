"""Скачивает кандидатов-мемов с Tenor (tenor.com) по поисковому запросу: прямые mp4, ключи не нужны.

Запуск:  python3 -I scripts/meme_fetch.py "sad hamster meme" inbox/memes/hamster [сколько=6]
Ищите по НАЗВАНИЮ мема (doge, stonks, monkey puppet, 6 7, aura), общие запросы ("грустно") дают старые англоязычные гифки.
Клипы мелкие (200–640 px), часть однокадровые (статичная картинка). Посмотреть: собрать контактный лист кадров и выбрать глазами.
Know Your Meme недоступен ботам (403) и видео не хранит; Giphy/Tenor API без ключа дают 403, поэтому разбор HTML страницы поиска.
"""

import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0"}


def main(query: str, out: Path, count: int = 6) -> None:
    out.mkdir(parents=True, exist_ok=True)
    url = "https://tenor.com/search/" + urllib.parse.quote(query.replace(" ", "-")) + "-gifs"
    html = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20).read().decode("utf8", "ignore")
    links = list(dict.fromkeys(re.findall(r"https://media\.tenor\.com/[^\"\\ ]+\.mp4", html)))[:count]
    for i, link in enumerate(links):
        (out / f"{i}.mp4").write_bytes(urllib.request.urlopen(urllib.request.Request(link, headers=UA), timeout=30).read())
        print(i, link)


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 6)
