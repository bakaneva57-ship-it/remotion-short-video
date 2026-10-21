"""Ищет видео в Pixabay и сохраняет превью для выбора.

Запуск: python3 -I scripts/pixabay_videos.py <папка_превью> "запрос 1" "запрос 2" ...
Ключ в .env (PIXABAY_KEY). Результат: <папка>/v<номер_запроса>-<n>.jpg и data/stock-video-candidates.json
"""

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh) AppleWebKit/605 Safari/605"}


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=40) as r:
        return r.read()


def key() -> str:
    for line in Path(".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("PIXABAY_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("нет PIXABAY_KEY в .env")


def main() -> None:
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    k = key(); items = []
    for qi, query in enumerate(sys.argv[2:], 1):
        params = {"key": k, "q": query, "per_page": 8, "order": "popular", "safesearch": "true"}
        data = json.loads(fetch("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(params)))
        print(f"[{qi}] {query}: {len(data['hits'])}")
        for n, hit in enumerate(data["hits"], 1):
            preview = out / f"v{qi}-{n}.jpg"
            try:
                preview.write_bytes(fetch(hit['videos']['small']['thumbnail']))
            except Exception:
                preview = None
            items.append({"q": qi, "n": n, "query": query, "id": hit["id"], "user": hit["user"], "page": hit["pageURL"],
                          "duration": hit["duration"], "tags": hit["tags"], "videos": hit["videos"], "preview": str(preview) if preview else None})
    Path("data").mkdir(exist_ok=True)
    Path("data/stock-video-candidates.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
