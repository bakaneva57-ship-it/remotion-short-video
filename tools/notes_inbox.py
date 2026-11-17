"""Входящие из Apple Заметок: заметки, в названии которых «для Клода», → новые строки с прошлого раза (knowledge/me/notes-inbox/)."""
import subprocess, pathlib, sys, datetime
OUT = pathlib.Path(__file__).resolve().parent.parent / "knowledge/me/notes-inbox"
OUT.mkdir(parents=True, exist_ok=True)
AS = '''tell application "Notes"
set r to ""
repeat with n in (notes whose name contains "для Клода" or name contains "ДЛЯ КЛОДА" or name contains "для клода")
set r to r & "@@NOTE@@" & (name of n) & linefeed & (plaintext of n) & linefeed & "@@LINKS@@" & (body of n)
end repeat
return r
end tell'''
import re, json
def add_cards(name, lines):
    """Новые строки заметки → сырые карточки доски (raw: true), Claude переформулирует по SMART."""
    p = OUT.parent.parent / "plan.json"
    d = json.loads(p.read_text())
    ids = {t["id"] for t in d["tasks"]}
    for i, l in enumerate(lines):
        if len(l.strip()) < 4 or l.strip() == name.strip():
            continue
        tid = f"t-note-{datetime.date.today():%m%d}-{abs(hash(l)) % 10**6}"
        if tid not in ids:
            d["tasks"].append(dict(id=tid, title=l.strip()[:80], said=f"{datetime.date.today():%d.%m}", quote=l.strip(),
                                   status="queue", board="ideas", stage="Б", raw=True, done_when="разобрать: идея/реф → в работу"))
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1))
raw = subprocess.run(["osascript", "-e", AS], capture_output=True, text=True, timeout=120).stdout
found = False
for chunk in raw.split("@@NOTE@@")[1:]:
    text, body = chunk.split("@@LINKS@@", 1)
    name = text.splitlines()[0].strip()
    links = sorted(set(re.findall(r'href="([^"]+)"', body)))
    cur = [l for l in text.splitlines() if l.strip()] + [f"ссылка: {u}" for u in links if u not in text]
    f = OUT / (re.sub(r"[^\wа-яА-Я-]+", "_", name) + ".txt")
    old = set(f.read_text().splitlines()) if f.exists() else set()
    new = [l for l in cur if l not in old]
    if new:
        found = True
        print(f"== {name}: новых строк {len(new)}")
        print("\n".join(new))
        add_cards(name, new)
        (OUT / "log.md").open("a").write(f"\n## {datetime.date.today()} {name}\n" + "\n".join(new) + "\n")
    f.write_text("\n".join(cur))
if not found and "--quiet" not in sys.argv:
    print("в заметках «для Клода» нового нет")
