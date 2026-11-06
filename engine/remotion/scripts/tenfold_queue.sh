# Очередь рендеров партии «как Тенфолд» по одному (6.11.2026): строки «<код> <N>» → tenfold_finish.sh; сводки дописываются в data/tenfold-queue.log.
# Запуск из engine/remotion: zsh scripts/tenfold_queue.sh data/tenfold-queue.txt   (код opus-lifehack → композиция Tenfold-Opus, имя opus-lifehack-<N>)
# Одна очередь вместо цепочек ожидания: цепочки «ждать, пока нет tenfold_finish» находили сами себя и стояли час (6.11).
set -u
cd "$(dirname "$0")/.." && source scripts/paths.sh
log=data/tenfold-queue.log
while read -r code n; do
  [ -z "$code" ] && continue
  if [ "$code" = opus-lifehack ]; then
    zsh scripts/render_draft.sh Tenfold-Opus "opus-lifehack-$n" > "public/opus-lifehack/render-$n.log" 2>&1 < /dev/null
    (cd ../.. && tools/factory critic "$RENDERS/ЧЕРНОВИКИ/opus-lifehack-$n-черновик.mp4" --ref ref:instagram:unknown:dervx-dtmst --draft \
      --plan engine/remotion/src/tenfold/opus-lifehack.json > "critic/opus-lifehack-$n.txt" 2>&1 < /dev/null)
    { echo "opus-lifehack черновик $n"; grep -E "Проверяющий|✗" "../../critic/opus-lifehack-$n.txt"; } >> $log
  else
    zsh scripts/tenfold_finish.sh "$code" "$n" >> $log 2>&1 < /dev/null
  fi
  echo "ГОТОВО $code $n" >> $log
done < "$1"
echo "ОЧЕРЕДЬ ПУСТА" >> $log
