#!/bin/bash
# Разовый запуск сверки обещаний после сброса лимита (21.11, её «да»). Сам себя выключает.
cd ~/content-factory
F=knowledge/queue/limit/сверка-обещаний.md
grep -q '^status: open' "$F" || { launchctl bootout gui/$(id -u)/local.content-factory.audit-once 2>/dev/null; exit 0; }
sed -i '' 's/^status: open/status: running/' "$F"
CF_MODEL=opus tools/claude_job.sh сверка-обещаний "$(sed -n '/## Задача/,$p' "$F")"
grep -q 'оборвано лимитом' <(tail -3 ~/Library/Logs/content-factory/claude-job.log) || sed -i '' 's/^status: running/status: done/' "$F"
# после сверки — пересборка чистовиков ЮДЖИСИ и выкладка (её задача 21.11)
G=knowledge/queue/limit/чистовики-юджиси-и-выкладка.md
grep -q '^status: open' "$G" && { sed -i '' 's/^status: open/status: running/' "$G"; tools/claude_job.sh чистовики-юджиси "$(sed -n '/## Задача/,$p' "$G")"; }
