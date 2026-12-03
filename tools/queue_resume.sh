#!/bin/bash
# Продолжить первую оборванную задачу из knowledge/queue/limit (21.11): чинит ошибку 17:35 —
# отложенная по лимиту задача теперь сама продолжается, когда лимит вернулся. Запускает диспетчер.
cd ~/content-factory
# 24.11: при лимите основного не выходим — claude_job.sh сам отдаст второму аккаунту (раньше чистовики лежали час)
# 27.11 её «если у Кодекса кончится лимит, ты подхватишь?»: задание Codex «failed» дольше 2 ч → передача Claude в queue/limit
/usr/bin/python3 - <<'PY'
import glob, os, re, time
for q in glob.glob("knowledge/queue/[0-9]*.md"):
    t = open(q).read()
    if not re.search(r"^status: failed", t, re.M) or time.time() - os.path.getmtime(q) < 7200: continue
    out = f"knowledge/queue/limit/codex-{os.path.basename(q)}"
    if os.path.exists(out): continue
    body = t.split("\n---\n", 1)[-1]
    open(out, "w").write(f"status: open\nот Codex (упало/лимит), передано Claude {time.strftime('%d.%m %H:%M')}\n\n## Задача\nЗадание Codex {os.path.basename(q)} не выполнено. Сначала посмотри, что Codex успел (HANDOFF-*-CODEX-*, git log), доделай остальное.\n\n{body}\n")
PY
f=$(grep -l '^status: open' knowledge/queue/limit/*.md 2>/dev/null | head -1)
[ -z "$f" ] && exit 0
name=$(basename "$f" .md)
pgrep -f "queue/limit/$name.md" >/dev/null && exit 0  # уже делается
sed -i '' 's/^status: open/status: running/' "$f"
CF_MODEL=${CF_MODEL:-sonnet} tools/claude_job.sh "$name" "Продолжи задачу из файла $f с места, где остановились (смотри knowledge/queue/progress/$name.md).

$(sed -n '/## Задача/,$p' "$f")"
if tail -3 ~/Library/Logs/content-factory/claude-job.log | grep -q "\[$name\] оборвано"; then
  sed -i '' 's/^status: running/status: open/' "$f"
else
  sed -i '' 's/^status: running/status: done/' "$f"
fi
