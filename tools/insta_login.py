"""Вход в Instagram API (вход через Instagram) по коду: секрет вводится скрыто, долгий ключ IGAA → Связка ключей.

Запуск в своём терминале: python3 tools/insta_login.py <Instagram app ID>
Печатает ссылку → «Разрешить» → вставить адрес https://example.com/?code=… → секрет приложения (скрыто).
Ключ на экран не печатается; кладётся в Связку ключей (content-factory-instagram), как ждёт engine/factory/insta.py.
"""
import getpass
import json
import subprocess
import sys
import urllib.parse
import urllib.request

REDIRECT = "https://example.com/"
SCOPES = "instagram_business_basic,instagram_business_manage_insights"


def post(url, data):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode())
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def main():
    app_id = sys.argv[1] if len(sys.argv) > 1 else input("Instagram app ID: ").strip()
    link = "https://www.instagram.com/oauth/authorize?" + urllib.parse.urlencode(
        {"client_id": app_id, "redirect_uri": REDIRECT, "response_type": "code", "scope": SCOPES})
    print("\n1) Откройте ссылку, войдите и нажмите «Разрешить»:\n\n" + link + "\n")
    subprocess.run(["open", link])
    back = input("2) Вставьте адрес, на который попали (https://example.com/?code=…): ").strip()
    code = urllib.parse.parse_qs(urllib.parse.urlparse(back).query).get("code", [back])[0].split("#")[0]
    secret = getpass.getpass("3) Instagram app secret (буквы не видно): ").strip()
    try:
        short = post("https://api.instagram.com/oauth/access_token", {
            "client_id": app_id, "client_secret": secret, "grant_type": "authorization_code",
            "redirect_uri": REDIRECT, "code": code})
        q = urllib.parse.urlencode({"grant_type": "ig_exchange_token", "client_secret": secret,
                                    "access_token": short["access_token"]})
        with urllib.request.urlopen("https://graph.instagram.com/access_token?" + q) as r:
            long_tok = json.load(r)
    except urllib.error.HTTPError as e:
        print("Ошибка Meta:", e.read().decode()[:400])
        sys.exit(1)
    tok = long_tok["access_token"]
    subprocess.run(["security", "add-generic-password", "-U", "-s", "content-factory-instagram",
                    "-a", "instagram", "-w", tok], check=True)
    print(f"\n✓ Ключ {tok[:4]}… сохранён в Связку ключей на {long_tok.get('expires_in', 0)//86400} дн. Напишите Claude «готово».")


if __name__ == "__main__":
    main()
