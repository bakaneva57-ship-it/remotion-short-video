#!/bin/bash
# Партия 24.11: темы строго по одной через recipe_reel.sh (её задание 24.11 «все сегодня»).
# stdin у рецепта = /dev/null (24.11: factory съедал список тем); готовые пропускаются; ждём чужой рендер.
cd ~/content-factory; P=knowledge/queue/progress/recipe-reel.md
while read n slug; do
  grep -q "shoot-24-11-t$n: готово" $P && continue
  while pgrep -f "recipe_reel.sh shoot-24-11" >/dev/null; do sleep 30; done
  tools/recipe_reel.sh shoot-24-11-t$n 1 video:dadaria-reels/s24-$(printf %02d $n)-$slug "черновик 1" </dev/null || echo "- $(date '+%d.%m %H:%M') shoot-24-11-t$n: СТОП (см. $P.log)" >> $P
done < "$1"
