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
half = len(tok) // 2
if len(tok) % 2 == 0 and tok[:half] == tok[half:]:
    tok = tok[:half]
    print("(ключ был вставлен дважды — взял один)")
print(f"Ключ начинается на {tok[:4]}…, длина {len(tok)}")
FB = "https://graph.facebook.com/v21.0"
me, err1 = call("https://graph.instagram.com/v21.0", "me", tok, fields="user_id,username")
if not me:  # ключ единого входа (EAA…): ищем Instagram-пользователя
    base, err2 = call(FB, "me", tok, fields="id,name")
    if not base:
        sys.exit(f"✗ Ключ не подошёл.\n  Instagram: {err1}\n  Facebook: {(err2 or '').replace(tok, '<ключ>')}")
    ig, _ = call(FB, base["id"], tok, fields="id,username")  # ключ сразу Instagram-пользователя
    if not (ig and ig.get("username")):
        ig = None
        pages, _ = call(FB, "me/accounts", tok, fields="instagram_business_account{id,username}")
        for pg in (pages or {}).get("data", []):
            a = pg.get("instagram_business_account")
            if a and (not ig or a.get("username") == nick):
                ig = a
    if not ig:
        sys.exit(f"✗ Ключ принят ({base.get('name') or base['id']}), но Instagram за ним не найден. Пришлите это Claude.")
    me = ig
uid = me.get("user_id") or me["id"]
known = [a for a in (env_get("INSTAGRAM_ACCOUNTS") or "").split(",") if a]
env_set({f"INSTAGRAM_TOKEN__{nick}": tok, f"INSTAGRAM_USER_ID__{nick}": uid,
         "INSTAGRAM_ACCOUNTS": ",".join(dict.fromkeys(known + [nick]))})
print(f"✓ @{me.get('username', nick)} сохранён. Напишите Claude «готово».")
