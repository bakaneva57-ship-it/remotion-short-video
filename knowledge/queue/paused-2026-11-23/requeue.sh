#!/bin/bash
cd ~/content-factory
while pgrep -f "claude_job.sh монтаж-съёмка-23-11" >/dev/null; do sleep 60; done
for f in knowledge/queue/paused-2026-11-23/*.txt; do
  a=$(sed 's#^/bin/bash tools/claude_job.sh ##' "$f"); n=${a%% *}; p=${a#* }
  tools/claude_job.sh "$n" "Продолжи по knowledge/queue/progress/$n.md, если есть. $p" < /dev/null
done
