"""Публикация ролика в Threads по официальному API (research/2026-11-16-автопостинг-и-риски-бана.md, карточка t-threads).

Запуск:  python3 tools/threads_post.py [видео.mp4|картинка.jpg] --text "текст поста" [--publish] [--video video:<проект>/<ролик>]
Без файла — текстовый пост (основной вид в Threads, её слова 16.11: «для тредс нам надо выкладывать посты будет»).
Без --publish — только проверка: видео загружается, Threads его принимает (контейнер FINISHED), но пост НЕ выходит.
С --publish — пост выходит (только по её «да» на конкретный ролик). Ключ: ~/.config/content-factory/threads.env (вне git).
Видео для Threads нужно по публичной ссылке: временно кладём на litterbox.catbox.moe (без регистрации, удаляется через 1 ч).
"""
import argparse
import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://graph.threads.net/v1.0"
ENV = Path.home() / ".config/content-factory/threads.env"


def token() -> str:
    for line in ENV.read_text().splitlines():
        if line.startswith("THREADS_TOKEN="):
            return line.split("=", 1)[1].strip()
    sys.exit(f"нет THREADS_TOKEN в {ENV}")


def call(method: str, path: str, **params: str) -> dict:
    params["access_token"] = token()
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    req = urllib.request.Request(url + ("?" + data.decode() if method == "GET" else ""), data=None if method == "GET" else data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Threads: {e.code} {e.read().decode()[:400]}")


def upload(video: Path) -> str:
    """Временная публичная ссылка на 1 час (litterbox). curl: --form-string для значений, файл через -F @."""
    r = subprocess.run(["curl", "-s", "-F", "reqtype=fileupload", "--form-string", "time=1h", "-F", f"fileToUpload=@{video}",
                        "https://litterbox.catbox.moe/resources/internals/api.php"], capture_output=True, text=True, timeout=900)
    url = r.stdout.strip()
    if not url.startswith("https://"):
        sys.exit(f"временная загрузка не удалась: {r.stdout[:200]} {r.stderr[:200]}")
    return url


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video", nargs="?", help="видео или картинка; без него — текстовый пост")
    ap.add_argument("--text", default="")
    ap.add_argument("--publish", action="store_true", help="опубликовать (иначе только проверка)")
    ap.add_argument("--video", dest="vid", help="video:<проект>/<ролик> — записать публикацию в Базу")
    a = ap.parse_args()
    if "—" in a.text or "–" in a.text:
        sys.exit("в тексте длинное тире — её правило 16.11: «не ставь длинные тире, они палят нейронку»")
    if len(a.text) > 500:
        sys.exit(f"текст {len(a.text)} знаков — у Threads предел 500")
    me = call("GET", "me", fields="id,username")
    if a.video:
        f = Path(a.video).expanduser()
        print("загружаю во временное хранилище…")
        url = upload(f)
        kind = "IMAGE" if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") else "VIDEO"
        box = call("POST", f"{me['id']}/threads", media_type=kind, **{"image_url" if kind == "IMAGE" else "video_url": url}, text=a.text)
    else:
        if not a.text.strip():
            sys.exit("пустой пост: нужен --text или файл")
        box = call("POST", f"{me['id']}/threads", media_type="TEXT", text=a.text)
    print(f"контейнер {box['id']}, жду обработки…")
    for _ in range(60):
        st = call("GET", box["id"], fields="status,error_message")
        if st.get("status") == "FINISHED":
            break
        if st.get("status") in ("ERROR", "EXPIRED"):
            sys.exit(f"Threads не принял видео: {st}")
        time.sleep(10)
    else:
        sys.exit("видео обрабатывается дольше 10 мин")
    if not a.publish:
        print(f"ПРОВЕРКА ОК: @{me['username']}, Threads принял пост, он НЕ опубликован (контейнер истечёт сам)")
        return 0
    post = call("POST", f"{me['id']}/threads_publish", creation_id=box["id"])
    link = call("GET", post["id"], fields="permalink").get("permalink", "")
    print(f"ОПУБЛИКОВАНО: {link}")
    if a.vid:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
        from factory import events as E
        E.emit("decision.recorded", a.vid, {"kind": "published", "platform": "threads", "url": link, "post_id": post["id"]},
               actor="claude", source="tools/threads_post.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
