#!/usr/bin/env python3
"""Защита от повторной выкладки (её вопрос 23.11 «как предотвратить задвоения?»).
Хук Claude Code на mcp__metricool__createScheduledPost:
  pre  — если подпись совпадает с уже вышедшим/поставленным роликом → запрет (exit 2) с объяснением;
  post — дописывает поставленный пост в реестр knowledge/me/published.jsonl.
Во время паузы Instagram блокируется независимо от подписи."""
import json, sys, re, pathlib, datetime
from urllib.parse import unquote, urlsplit
H = pathlib.Path(__file__).resolve().parent.parent
REG = H / "knowledge/me/published.jsonl"
HISTORY = REG.with_suffix(".md")
def key(t): return re.sub(r"[^a-zа-яё0-9]", "", (t or "").lower().split("dadaria.ru")[0])[:60]


def video_keys(info):
    values = [(info.get("youtubeData") or {}).get("title")]
    for item in info.get("media") or []:
        url = item.get("url", "") if isinstance(item, dict) else item
        if isinstance(url, str):
            values.append(pathlib.PurePosixPath(unquote(urlsplit(url).path)).stem)
    return {key(value) for value in values if value}


def history_match(identities, networks):
    aliases = {"IG": "instagram", "TT": "tiktok", "YT": "youtube",
               "FB": "facebook", "LI": "linkedin"}
    if not identities or not HISTORY.exists():
        return None
    for line in HISTORY.read_text().splitlines():
        cells = line.split("|")
        if len(cells) < 4 or not cells[0].startswith("- "):
            continue
        slug, _, title = cells[1].strip().partition(" «")
        if not identities.intersection({key(slug), key(title)}):
            continue
        listed = re.split(r"\s*[+,]\s*", cells[3].split("(")[0].strip())
        if networks.intersection(aliases.get(net, net.lower()) for net in listed):
            return cells[0][2:].strip()
    return None


mode = sys.argv[1]; ev = json.load(sys.stdin); inp = ev.get("tool_input", {})
info = inp.get("info", {}); info = json.loads(info) if isinstance(info, str) else info
nets = sorted(p["network"].lower() for p in info.get("providers", []) if p.get("network"))
if mode == "pre" and "instagram" in nets and not info.get("draft"):
    print("Instagram на паузе до прямого разрешения Даши. Убери Instagram из списка площадок.", file=sys.stderr)
    sys.exit(2)
text = info.get("text", ""); k = key(text)
if info.get("draft"): sys.exit(0)
identities = video_keys(info)
rows = [json.loads(l) for l in REG.read_text().splitlines() if l.strip()] if REG.exists() else []
if mode == "pre":
    hit = [r for r in rows if set(r["nets"]) & set(nets) and (
        (len(k) >= 15 and r["key"][:30] == k[:30])
        or identities.intersection(r.get("video_keys", []))
    )]
    if hit:
        print(f"ПОВТОР: этот ролик уже выходил/стоит ({hit[0]['date']}, {', '.join(hit[0]['nets'])}). "
              "Повторную версию ролика не ставим. Реестр: knowledge/me/published.jsonl", file=sys.stderr)
        sys.exit(2)
    date = history_match(identities, set(nets))
    if date:
        print(f"ПОВТОР: исходник или заголовок ролика уже в реестре ({date}).", file=sys.stderr)
        sys.exit(2)
else:
    if len(k) < 15 and not identities:
        sys.exit(0)
    with REG.open("a") as f:
        f.write(json.dumps({"key": k, "date": info.get("publicationDate", {}).get("dateTime", str(datetime.date.today())),
                            "nets": nets, "text": text[:80], "video_keys": sorted(identities)}, ensure_ascii=False) + "\n")
