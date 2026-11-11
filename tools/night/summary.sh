#!/bin/zsh
# Ночной итог дня (её решение 11.11: «сам подводи в конце дня в 00:00 итоги и закрывай карточки»): выжимка скриптом → один вызов Claude Sonnet правит только knowledge/plan.json → коммит.
cd "$(dirname "$0")/../.." || exit 1
DAY=$(date -v-1d +%F); LOG=~/Library/Logs/factory-night.log
B=$(python3 tools/night/brief.py $DAY)
PROMPT="Ты подводишь итог дня $DAY контент-завода. Правила: knowledge/rules/night-summary.md (прочитай). Выжимка дня ниже. Правь ТОЛЬКО knowledge/plan.json.

$B"
echo "== $(date) итог $DAY" >> $LOG
claude -p "$PROMPT" --model sonnet --max-turns 12 --allowedTools "Read" "Edit(knowledge/plan.json)" >> $LOG 2>&1
python3 -c "import json;json.load(open('knowledge/plan.json'))" || { git checkout knowledge/plan.json; echo "plan.json сломан — откат" >> $LOG; exit 1; }
git add knowledge/plan.json && git commit -qm "Итог дня $DAY (ночной, автоматически)

Co-Authored-By: Claude Sonnet <noreply@anthropic.com>" && git push -q >> $LOG 2>&1
