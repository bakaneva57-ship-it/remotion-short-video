#!/bin/bash
# Партия 25.11: темы строго по одной через recipe_reel.sh (по образцу shoot24_rest.sh).
# stdin у рецепта = /dev/null; готовые пропускаются; ждём чужой рендер.
cd ~/content-factory; P=knowledge/queue/progress/recipe-reel.md
while read n slug; do
  grep -q "shoot-25-11-t$n: готово" $P && continue
  while pgrep -f "recipe_reel.sh shoot-25-11" >/dev/null; do sleep 30; done
  tools/recipe_reel.sh shoot-25-11-t$n 1 video:dadaria-reels/s25-$(printf %02d $n)-$slug "черновик 1" </dev/null || echo "- $(date '+%d.%m %H:%M') shoot-25-11-t$n: СТОП (см. $P.log)" >> $P
done < "$1"
