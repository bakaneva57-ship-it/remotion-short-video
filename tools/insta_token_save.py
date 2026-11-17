"""Сохранить ключ Instagram второго аккаунта из кабинета Meta («Сгенерировать маркер») в .env: python3 tools/insta_token_save.py <ник>. Ключ вводится скрыто."""
import getpass, json, os, sys, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from insta_login import env_get, env_set


def call(host, path, tok, **p):
    url = f"{host}/{path}?" + urllib.parse.urlencode({**p, "access_token": tok})
    try:
        return json.load(urllib.request.urlopen(url, timeout=30)), None
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            return None, json.loads(body)["error"]["message"]
        except (ValueError, KeyError):
            return None, body[:300]


nick = sys.argv[1] if len(sys.argv) > 1 else input("Ник нового Инстаграма (без @): ").strip()
tok = "".join(getpass.getpass("Вставьте ключ (буквы не видно), Enter: ").split())  # убрать пробелы и переносы
print(f"Ключ начинается на {tok[:4]}…, длина {len(tok)}")
me, err1 = call("https://graph.instagram.com/v21.0", "me", tok, fields="user_id,username")
if not me:
    me, err2 = call("https://graph.facebook.com/v21.0", "me", tok, fields="id,username")
    if not me:
        sys.exit(f"✗ Ключ не подошёл.\n  Instagram: {err1}\n  Facebook: {err2}")
uid = me.get("user_id") or me["id"]
known = [a for a in (env_get("INSTAGRAM_ACCOUNTS") or "").split(",") if a]
env_set({f"INSTAGRAM_TOKEN__{nick}": tok, f"INSTAGRAM_USER_ID__{nick}": uid,
         "INSTAGRAM_ACCOUNTS": ",".join(dict.fromkeys(known + [nick]))})
print(f"✓ @{me.get('username', nick)} сохранён. Напишите Claude «готово».")
