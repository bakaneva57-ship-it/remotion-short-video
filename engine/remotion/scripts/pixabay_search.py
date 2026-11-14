"""Ищет картинки в Pixabay под запросы и сохраняет превью для просмотра.

Запуск: python3 -I scripts/pixabay_search.py <папка_для_превью> "запрос 1" "запрос 2" ...
Ключ берётся из файла .env (PIXABAY_KEY=...), в git он не попадает.
Результат: превью <папка>/<номер_запроса>-<id>.jpg и список data/stock-candidates.json.
"""

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path


# Pixabay отвечает 403 на запросы со стандартной подписью Python, поэтому представляемся браузером.
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh) AppleWebKit/605 Safari/605"}


def fetch(url: str, tries: int = 3) -> bytes:
    """Ошибка 429 (слишком часто, ловушка 3 раза до 14.11) — ждём 60 с и повторяем, а не падаем."""
    import time
    import urllib.error
    for i in range(tries):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            print("Pixabay: 429, жду 60 с", flush=True)
            time.sleep(60)
    raise RuntimeError("unreachable")


def load_key() -> str:
    for line in Path(".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("PIXABAY_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("В .env нет PIXABAY_KEY")


def search(key: str, query: str) -> list[dict]:
    params = {
        "key": key,
        "q": query,
        "image_type": "photo",
        "orientation": "horizontal",
        "min_width": 1280,
        "safesearch": "true",
        "order": "popular",
        "per_page": 8,
    }
    url = "https://pixabay.com/api/?" + urllib.parse.urlencode(params)
    return json.loads(fetch(url))["hits"]


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    key = load_key()
    candidates = []
    for query_index, query in enumerate(sys.argv[2:], start=1):
        hits = search(key, query)
        print(f"[{query_index}] {query}: {len(hits)} найдено")
        for hit in hits:
            preview = out_dir / f"{query_index}-{hit['id']}.jpg"
            preview.write_bytes(fetch(hit["webformatURL"]))
            candidates.append(
                {
                    "query": query,
                    "id": hit["id"],
                    "tags": hit["tags"],
                    "user": hit["user"],
                    "pageURL": hit["pageURL"],
                    "largeImageURL": hit["largeImageURL"],
                    "preview": str(preview),
                }
            )
    Path("data").mkdir(exist_ok=True)
    Path("data/stock-candidates.json").write_text(
        json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
