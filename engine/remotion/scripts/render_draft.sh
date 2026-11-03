#!/bin/zsh
# Черновик для проверки: половинный размер (540x960), без шейдерных переходов и размытия под плашками.
# Запуск: zsh scripts/render_draft.sh <Композиция> [имя]      например: zsh scripts/render_draft.sh Vlad-Final vlad-final
# Результат: ~/Movies/Ролики/ЧЕРНОВИКИ/<имя>-черновик.mp4 (в 3–4 раза быстрее полного рендера).
comp=${1:?укажите композицию, например Vlad-Final}
name=${2:-$comp}
cd "$(dirname "$0")/.." && source scripts/paths.sh
mkdir -p "$RENDERS/ЧЕРНОВИКИ"
npx remotion render "$comp" "$RENDERS/ЧЕРНОВИКИ/""$name"-черновик.mp4 --scale=0.5 --concurrency=2 --crf=30 --props='{"draft":true}' --port=${PORT:-3170} --timeout=600000
