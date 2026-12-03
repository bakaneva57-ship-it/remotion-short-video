#!/bin/bash
cd "$HOME/content-factory" || exit 1
exec tools/claude_job.sh редактор-threads "Ты — роль «Редактор Threads». Сейчас $(date "+%d.%m.%Y %H:%M"). Прочитай knowledge/roles/редактор-threads.md и выполни все шаги без вопросов."
