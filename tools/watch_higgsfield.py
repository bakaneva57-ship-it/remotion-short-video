"""Сторож Higgsfield: новые записи changelog, репозитории higgsfield-ai на GitHub, версии CLI и навыков; бесплатно, ничего не ставит.
Запуск: python3 tools/watch_higgsfield.py [--if-older ДНЕЙ]
Состояние: knowledge/research/higgsfield-watch.json; новое дописывается сверху в knowledge/research/higgsfield-watch.md.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(HOME, "knowledge/research/higgsfield-watch.json")
REPORT = os.path.join(HOME, "knowledge/research/higgsfield-watch.md")
UA = {"User-Agent": "content-factory-watch/1.0"}


def get(url, accept=None):
    h = dict(UA)
    if accept:
        h["Accept"] = accept
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40).read().decode("utf-8", "replace")


def snapshot():
    snap = {}
    page = get("https://higgsfield.ai/creator-hub/changelog")
    snap["changelog"] = [html.unescape(t).strip() for t in re.findall(r"<h2[^>]*>([^<]{3,160})</h2>", page)][:60]
    repos = json.loads(get("https://api.github.com/orgs/higgsfield-ai/repos?per_page=100&sort=pushed"))
    snap["repos"] = {r["name"]: {"pushed": r["pushed_at"], "desc": (r["description"] or "")[:120]} for r in repos}
    for repo in ("skills", "cli", "higgsfield-video-engineer"):
        try:
            commits = json.loads(get(f"https://api.github.com/repos/higgsfield-ai/{repo}/commits?per_page=15"))
            snap[f"commits:{repo}"] = [
                {"sha": c["sha"][:7], "date": c["commit"]["author"]["date"][:10], "msg": c["commit"]["message"].splitlines()[0][:120]}
                for c in commits
            ]
        except Exception as e:  # репозиторий могли переименовать
            snap[f"commits:{repo}"] = [{"sha": "-", "date": "-", "msg": f"ошибка: {e}"}]
    try:
        snap["npm_cli"] = json.loads(get("https://registry.npmjs.org/@higgsfield/cli/latest"))["version"]
    except Exception as e:
        snap["npm_cli"] = f"ошибка: {e}"
    return snap


def diff(old, new):
    lines = []
    seen = set(old.get("changelog", []))
    fresh = [t for t in new["changelog"] if t not in seen]
    if fresh:
        lines.append("**Changelog (новое):** " + "; ".join(fresh))
    for name, r in new["repos"].items():
        o = old.get("repos", {}).get(name)
        if o is None:
            lines.append(f"**Новый репозиторий** `{name}`: {r['desc']}")
        elif o["pushed"] != r["pushed"] and name in ("skills", "cli", "higgsfield-video-engineer", "higgsfield-js", "app-templates"):
            lines.append(f"Обновлён `{name}` ({r['pushed'][:10]})")
    for key in [k for k in new if k.startswith("commits:")]:
        old_sha = {c["sha"] for c in old.get(key, [])}
        newc = [c for c in new[key] if c["sha"] not in old_sha]
        if newc:
            lines.append(f"Коммиты `{key[8:]}`: " + "; ".join(f"{c['date']} {c['msg']}" for c in newc[:8]))
    if old.get("npm_cli") != new["npm_cli"]:
        lines.append(f"CLI `@higgsfield/cli`: {old.get('npm_cli', '—')} → {new['npm_cli']} (обновить: `sudo npm i -g @higgsfield/cli`)")
    return lines


def main():
    old = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    if "--if-older" in sys.argv and old.get("checked"):
        days = float(sys.argv[sys.argv.index("--if-older") + 1])
        if dt.datetime.now() - dt.datetime.fromisoformat(old["checked"]) < dt.timedelta(days=days):
            print(f"Higgsfield: проверяли {old['checked'][:10]}, рано")
            return
    new = snapshot()
    new["checked"] = dt.datetime.now().isoformat(timespec="minutes")
    lines = diff(old, new) if old else ["Первый снимок: " + f"{len(new['changelog'])} записей changelog, {len(new['repos'])} репозиториев, CLI {new['npm_cli']}"]
    json.dump(new, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    head = "# Сторож Higgsfield\n\nЗапуск: `python3 tools/watch_higgsfield.py`. Новое сверху; разбор интересного — в исследования.\n"
    body = open(REPORT, encoding="utf-8").read().split("\n", 3)[-1] if os.path.exists(REPORT) else ""
    entry = f"\n## {new['checked'][:10]}\n" + ("\n".join(f"- {l}" for l in lines) if lines else "- Без изменений") + "\n"
    open(REPORT, "w", encoding="utf-8").write(head + entry + body)
    print("\n".join(lines) if lines else "Higgsfield: без изменений")


if __name__ == "__main__":
    main()
