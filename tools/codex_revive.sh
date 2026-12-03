#!/bin/zsh
# 20:12 ежедневно (её просьба 20.11): лимит Codex сбрасывается в 8:10 — задачи, упавшие из-за лимита, вернуть в очередь и запустить Codex.
cd $HOME/content-factory || exit 0
# 25.11: возвращаем только упавшие ИЗ-ЗА ЛИМИТА (лог с «usage limit»), все номера, не только 0*; запуск каждый час (launchd codex-revive)
for f in knowledge/queue/[0-9]*.md; do
  grep -q '^status: failed' "$f" || continue
  lg="knowledge/sessions/codex-logs/queue-$(basename "$f" .md).log"
  grep -q "usage limit" "$lg" 2>/dev/null || continue
  sed -i '' 's/^status: failed/status: new/' "$f" && echo "$(date '+%F %T') вернул в очередь после лимита: $f"
done
python3 tools/codex_queue.py
