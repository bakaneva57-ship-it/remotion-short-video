#!/usr/bin/env python3
"""ВК Клипы через REST Postmypost (её токен 24.11, ~/.config/factory/postmypost_token).
Фоновый Claude не видит Postmypost-коннектор, поэтому Выкладчик ставит ВК этим скриптом.

  tools/vk_post.py post <video_url> "<ISO время, напр. 2026-11-25T10:17:00+07:00>" "<название>" "<подпись>"
  tools/vk_post.py list <YYYY-MM-DD>      # что стоит/вышло в ВК на дату (статус, ссылка)
"""
import json, sys, time, pathlib, urllib.request

B = "https://api.postmypost.io/v4.1"
PROJECT, ACCOUNT = 377218, 2423591  # «Личный проект», группа ВК «эстетический оргазм»
TOK = (pathlib.Path.home() / ".config/factory/postmypost_token").read_text().strip()


def call(method, path, body=None):
    req = urllib.request.Request(B + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"{}")


def post(url, at, title, text):
    for p in call("GET", f"/publications?project_id={PROJECT}").get("data", []):
        if any(d.get("title") == title for d in p.get("details", [])):
            print("уже стоит:", p["id"]); return
    up = call("POST", "/upload/init", {"project_id": PROJECT, "url": url})
    for _ in range(90):  # до 15 мин
        st = call("GET", f"/upload/status?id={up['id']}")
        if st.get("file_id"): break
        time.sleep(10)
    else:
        sys.exit("файл не загрузился в Postmypost за 15 мин")
    r = call("POST", "/publications", {"project_id": PROJECT, "post_at": at, "account_ids": [ACCOUNT], "publication_status": 5,
              "details": [{"account_id": ACCOUNT, "publication_type": 4, "title": title, "content": text, "file_ids": [st["file_id"]]}]})
    print("ВК поставлен:", r.get("id"), at, title)


def lst(day):
    for p in call("GET", f"/publications?project_id={PROJECT}").get("data", []):
        if p.get("post_at", "")[:10] != day:
            continue
        for ps in p.get("posts", []):
            print(p["post_at"], "вышел" if ps.get("post_status") == 1 else f"статус {ps.get('post_status')}",
                  ps.get("url", ""), p["details"][0].get("title", ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["post"] and len(a) == 5: post(*a[1:])
    elif a[:1] == ["list"] and len(a) == 2: lst(a[1])
    else: sys.exit(__doc__)
