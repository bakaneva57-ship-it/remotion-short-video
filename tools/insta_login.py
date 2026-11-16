"""Вход в Instagram API (Unified login, graph.facebook.com): права на чтение + статистику → долгий ключ EAA в .env.

Запуск в своём терминале: python3 tools/insta_login.py [App ID] [config_id]   (по умолчанию из .env: INSTAGRAM_APP_ID, INSTAGRAM_CONFIG_ID)
Вход для бизнеса выдаёт права по «Конфигурации» (config_id), а не по scope: в конфигурации должна быть instagram_manage_insights.
Перед первым запуском в кабинете Meta: «Настройки входа через Facebook» → Valid OAuth Redirect URIs → https://example.com/
Печатает ссылку → «Продолжить/Разрешить» → вставить адрес https://example.com/?code=… → секрет приложения (скрыто).
Показывает права и срок ключа (debug_token). Ключ на экран не печатается; пишется в .env (INSTAGRAM_TOKEN, права 600).
"""
import datetime
import getpass
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

G = "https://graph.facebook.com/v21.0"
REDIRECT = "https://example.com/"
SCOPES = "instagram_basic,instagram_manage_insights,pages_show_list,pages_read_engagement"
ENV = Path(__file__).resolve().parents[1] / ".env"


def env_get(name):
    if ENV.exists():
        for line in ENV.read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() == name:
                return v.strip()
    return None


def env_set(values):
    lines = ENV.read_text().splitlines() if ENV.exists() else []
    lines = [l for l in lines if l.partition("=")[0].strip() not in values]
    lines += [f"{k}={v}" for k, v in values.items()]
    old = os.umask(0o077)
    ENV.write_text("\n".join(lines) + "\n")
    os.umask(old)
    ENV.chmod(0o600)


def get(path, **params):
    url = f"{G}/{path}?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit("Ошибка Meta: " + e.read().decode(errors="replace")[:400])


def main():
    app_id = (sys.argv[1] if len(sys.argv) > 1 else env_get("INSTAGRAM_APP_ID")) or input("App ID: ").strip()
    config = (sys.argv[2] if len(sys.argv) > 2 else env_get("INSTAGRAM_CONFIG_ID")) or ""
    q = {"client_id": app_id, "redirect_uri": REDIRECT, "response_type": "code"}
    q.update({"config_id": config} if config else {"scope": SCOPES})
    link = "https://www.facebook.com/v21.0/dialog/oauth?" + urllib.parse.urlencode(q)
    print("\n1) Откройте ссылку, выберите аккаунт Instagram и страницу, нажмите «Продолжить»:\n\n" + link + "\n")
    subprocess.run(["open", link])
    back = input("2) Вставьте адрес, на который попали (https://example.com/?code=…): ").strip()
    code = urllib.parse.parse_qs(urllib.parse.urlparse(back).query).get("code", [back])[0].split("#")[0]
    secret = getpass.getpass("3) App secret (Настройки → Основное, буквы не видно): ").strip()

    short = get("oauth/access_token", client_id=app_id, client_secret=secret, redirect_uri=REDIRECT, code=code)
    long_tok = get("oauth/access_token", grant_type="fb_exchange_token", client_id=app_id, client_secret=secret,
                   fb_exchange_token=short["access_token"])["access_token"]

    d = get("debug_token", input_token=long_tok, access_token=f"{app_id}|{secret}").get("data", {})
    exp = d.get("expires_at") or 0
    print("\nПрава:", ", ".join(d.get("scopes", [])))
    print("Срок:", datetime.datetime.fromtimestamp(exp).strftime("%d.%m.%Y") if exp else "без срока")
    if "instagram_manage_insights" not in d.get("scopes", []):
        print("⚠ нет instagram_manage_insights — охваты не придут. Добавьте право в «Разрешения и функции» и войдите снова.")

    ig_id = None
    for page in get("me/accounts", fields="name,instagram_business_account{id,username}", access_token=long_tok).get("data", []):
        acc = page.get("instagram_business_account")
        if acc:
            ig_id = acc["id"]
            print(f"Instagram: @{acc.get('username')} (страница «{page.get('name')}»)")
            break
    values = {"INSTAGRAM_TOKEN": long_tok, "INSTAGRAM_APP_ID": app_id, **({"INSTAGRAM_CONFIG_ID": config} if config else {})}
    if ig_id:
        values["INSTAGRAM_USER_ID"] = ig_id
    env_set(values)
    print(f"\n✓ Ключ {long_tok[:4]}… сохранён в .env. Напишите Claude «готово».")


if __name__ == "__main__":
    main()
