#!/bin/zsh
# 25.11 её «да» (пункт 4): в 23:00 — если на ночь в очереди claude_job меньше 3 задач, ночной планировщик сам добирает из доски «Ключевое» (монтаж первым).
# В 07:00 (аргумент report) — строка в Telegram: что за ночь стартовало/закончилось/оборвалось.
H=$HOME/content-factory; cd $H || exit 0
LOG=$HOME/Library/Logs/content-factory/claude-job.log
if [ "$1" = report ]; then
  D=$(date +%d.%m); N=$(grep -E "^$D 0[0-6]:" $LOG)
  S=$(echo "$N" | grep -c "старт"); E=$(echo "$N" | grep -c "конец"); L=$(echo "$N" | grep -c "лимит")
  tools/notify_phone.sh "🌙 Ночь $D" "запусков $S, закончено $E, лимит $L. Подробно — Студия «Мне»."
  exit 0
fi
# не спать до 10:00 (причина №1 пустых ночей: Mac засыпал); крышку закрывать нельзя — от неё не спасает
pgrep -x caffeinate >/dev/null || nohup caffeinate -i -s -t 39600 >/dev/null 2>&1 &
W=$(ls .claude/job-slots.wait 2>/dev/null | wc -l | tr -d ' '); R=$(ls .claude/job-slots 2>/dev/null | wc -l | tr -d ' ')
Q=$(pgrep -f "claude_job.sh" | wc -l | tr -d ' ')
echo "$(date '+%d.%m %H:%M') [night-fill] в очереди процессов: $Q (идёт $R, ждут $W)" >> $LOG
[ "$Q" -ge 3 ] && exit 0
nohup bash tools/claude_job.sh night-plan "Ночной планировщик (23:00). В фоновой очереди меньше 3 задач на ночь. Открой доску Студии (knowledge/plan.json, раздел «Ключевое») и HANDOFF последний; выбери 3 задачи, которые можно сделать без неё ночью (монтаж и чистовики первыми, потом исследование/код; без трат, удалений и публикаций, кроме одобренной выкладки). Каждую поставь отдельным вызовом: nohup bash tools/claude_job.sh <имя> \"<полное задание>\" &. Запиши выбор в knowledge/queue/progress/night-plan.md и закончи — сам задачи не выполняй." >/dev/null 2>&1 &
