#!/bin/zsh
# Черновик для проверки: половинный размер (540x960), без шейдерных переходов и размытия под плашками.
# Запуск: zsh scripts/render_draft.sh <Композиция> [имя]      например: zsh scripts/render_draft.sh Vlad-Final vlad-final
# Сторож: рендер дольше RENDER_LIMIT секунд (по умолчанию 1500 = 25 мин) останавливается сам, чтобы не висеть часами (9.11.2026: висел 15 ч).
# Результат: ~/Movies/Ролики/ЧЕРНОВИКИ/<имя>-черновик.mp4 (в 3–4 раза быстрее полного рендера).
comp=${1:?укажите композицию, например Vlad-Final}
name=${2:-$comp}
cd "$(dirname "$0")/.." && source scripts/paths.sh
mkdir -p "$RENDERS/ЧЕРНОВИКИ"
python3 ../../tools/heat_guard.py --wait  # t-heat-guard 15.11: зарядка, без перегрева, один рендер
npx remotion render "$comp" "$RENDERS/ЧЕРНОВИКИ/""$name"-черновик.mp4 --scale=0.5 --concurrency=2 --crf=30 --props='{"draft":true}' --port=${PORT:-3170} --timeout=600000 &
pid=$!
waited=0
while kill -0 $pid 2>/dev/null; do
  sleep 5; waited=$((waited + 5))
  if (( waited > ${RENDER_LIMIT:-1500} )); then
    echo "Рендер $comp идёт дольше ${RENDER_LIMIT:-1500} с — останавливаю (сторож)." >&2
    pkill -P $pid; kill $pid 2>/dev/null; pkill -f "remotion render $comp "
    exit 124
  fi
done
wait $pid
