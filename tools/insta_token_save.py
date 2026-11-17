"""Сохранить ключ Instagram (вход через Instagram, IGAA…) второго аккаунта в .env: python3 tools/insta_token_save.py <ник>. Ключ вводится скрыто."""
import getpass, json, sys, urllib.request, urllib.parse
sys.path.insert(0, __import__("os").path.dirname(__file__))
from insta_login import env_get, env_set
nick = sys.argv[1] if len(sys.argv) > 1 else input("Ник нового Инстаграма (без @): ").strip()
tok = getpass.getpass("Вставьте ключ (буквы не видно), Enter: ").strip()
try:
    me = json.load(urllib.request.urlopen("https://graph.instagram.com/v21.0/me?" + urllib.parse.urlencode({"fields": "user_id,username", "access_token": tok}), timeout=30))
except Exception as e:
    sys.exit(f"✗ Ключ не подошёл: {e}")
known = [a for a in (env_get("INSTAGRAM_ACCOUNTS") or "").split(",") if a]
env_set({f"INSTAGRAM_TOKEN__{nick}": tok, f"INSTAGRAM_USER_ID__{nick}": me.get("user_id") or me["id"],
         "INSTAGRAM_ACCOUNTS": ",".join(dict.fromkeys(known + [nick]))})
print(f"✓ @{me.get('username')} сохранён. Напишите Claude «готово».")
