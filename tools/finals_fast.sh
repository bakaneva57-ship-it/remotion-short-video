#!/bin/bash
# Быстрый чистовик без Claude (24.11): одобренная версия → final_render.py → ЧИСТОВЫЕ + Студия. ~5–15 мин на ролик.
# Использование: tools/finals_fast.sh "4:03:yujisi-4-studio" "5:02:yujisi-5-деньги-заканчиваются" ...
cd ~/content-factory; P=knowledge/queue/progress/finals-fast.md; PY=engine/remotion/.venv/bin/python
for x in "$@"; do IFS=: read n m vid <<<"$x"
  echo "- $(date '+%d.%m %H:%M') старт yuj$n/$m" >>$P
  D=engine/remotion/public/etot/yuj$n-$m; mkdir -p $D; shopt -s nullglob
  for f in projects/dadaria-reels/media/clip-inserts/yuj$n/$m/*.{mp4,jpg,png,gif}; do [ -e "$D/$(basename "$f")" ] || cp "$f" "$D/"; done  # 24.11: мемы *-loop не доезжали в public
  if $PY tools/final_render.py yuj$n $((10#$m)) --video video:dadaria-reels/$vid --name "юджиси-$n-${vid#yujisi-$n-}" >>$P 2>&1; then
    echo "- $(date '+%d.%m %H:%M') готово yuj$n ✓" >>$P
    tools/factory video ask "video:dadaria-reels/$vid" "Чистовик готов — посмотри. Если ок, ставлю в выкладку." --choice "Ок, выкладывай" --choice "Ещё правки" >>$P 2>&1  # 24.11: на просмотр — только в Студию «Мне»
  else echo "- $(date '+%d.%m %H:%M') ОШИБКА yuj$n" >>$P; fi
done
