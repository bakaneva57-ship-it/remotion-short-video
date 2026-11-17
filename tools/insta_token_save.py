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
        import re
        return None, re.sub(r"(EAA|IG)\w{10,}", "<ключ>", f"HTTP {e.code}: {body[:400]}")


nick = sys.argv[1] if len(sys.argv) > 1 else input("Ник нового Инстаграма (без @): ").strip()
tok = "".join(getpass.getpass("Вставьте ключ (буквы не видно), Enter: ").split())  # убрать пробелы и переносы
half = len(tok) // 2
if len(tok) % 2 == 0 and tok[:half] == tok[half:]:
    tok = tok[:half]
    print("(ключ был вставлен дважды — взял один)")
print(f"Ключ начинается на {tok[:4]}…, длина {len(tok)}")
known = [a for a in (env_get("INSTAGRAM_ACCOUNTS") or "").split(",") if a]
env_set({f"INSTAGRAM_TOKEN__{nick}": tok, "INSTAGRAM_ACCOUNTS": ",".join(dict.fromkeys(known + [nick]))})
print(f"✓ Ключ для @{nick} сохранён. Дальше Claude проверит сам — напишите «готово».")
