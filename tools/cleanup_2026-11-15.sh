#!/bin/zsh
# Чистка диска 15.11 (t-disk-free): удаляет промежуточные черновики из списка HANDOFF-2026-11-15-3 (её «да» 15.11). Готовые ролики и Базу не трогает.
# Запуск: zsh tools/cleanup_2026-11-15.sh
cd "$(dirname "$0")/.." || exit 1
source engine/remotion/scripts/paths.sh; R=$RENDERS/ЧЕРНОВИКИ/нарезка
L=( $R/нарезка-tf-content-01-база-до-ч3.mp4 $R/нарезка-ugc-servis-01-база-до-ч2.mp4 $R/нарезка-ugc-servis-02-ЮДЖИСИ-v2.mp4
    $R/нарезка-ugc-servis-02-ЮДЖИСИ-v3.mp4 $R/нарезка-ugc-servis-01-вариант-Б-без-пауз.mp4
    projects/dadaria-reels/media/clip-inserts/girl-{club,men,cruelty}/01/base-before-t2.mp4 $R/*вариант-Б-слайд-сверху*.mp4(N) )
df -h ~ | tail -1
for f in $L; do
  if grep -qF "${f:t}" base/events/*.jsonl; then echo "оставлен (есть в Базе): ${f:t}"; else rm -f "$f" && echo "удалён: ${f:t}"; fi
done
rm -rf engine/remotion/work/yt && echo "удалена папка engine/remotion/work/yt (работа 27–29.10)"
df -h ~ | tail -1
