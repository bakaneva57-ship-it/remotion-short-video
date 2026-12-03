#!/bin/zsh
# Освобождение места (её решение 20.11: «удаляй сам, как только видишь, что мало»).
# Удаляет ТОЛЬКО:
#  1) видео из ~/Downloads, у которых есть точная копия (то же имя и размер) в ~/content-factory/projects/*/media;
#  2) файлы в ~/Movies/Ролики/ЧЕРНОВИКИ старше 7 дней.
# НЕ трогает: ЧИСТОВЫЕ, ГОТОВЫЕ, Базу, проекты, всё остальное.
# Запуск: tools/disk_free.sh [--if-below ГБ]   Журнал: ~/Library/Logs/content-factory/disk.log
free_gb() { df -g / | tail -1 | awk '{print $4}'; }
if [ "$1" = "--if-below" ] && [ "$(free_gb)" -ge "${2:-10}" ]; then exit 0; fi
before=$(df -m / | tail -1 | awk '{print $4}')
MEDIA=$HOME/content-factory/projects
find "$HOME/Downloads" -type f \( -iname '*.mov' -o -iname '*.mp4' \) -print0 | while IFS= read -r -d '' f; do
  n=$(basename "$f"); s=$(stat -f%z "$f")
  c=$(find "$MEDIA" -path '*/media/*' -type f -name "$n" -size "${s}c" -print -quit 2>/dev/null)
  [ -n "$c" ] && rm -f "$f" && echo "удалён дубль: $f (копия $c)"
done
find "$HOME/Downloads" -mindepth 1 -type d -empty -delete 2>/dev/null
RENDERS=$(cd "$(dirname "$0")/../engine/remotion/scripts" && python3 -c "from paths import RENDERS; print(RENDERS)")
find "$RENDERS/ЧЕРНОВИКИ" -type f -mtime +7 -print -delete 2>/dev/null | sed 's/^/старый черновик: /'
after=$(df -m / | tail -1 | awk '{print $4}')
echo "$(date '+%F %T') disk_free: свободно было ${before} МБ, стало ${after} МБ" | tee -a "$HOME/Library/Logs/content-factory/disk.log"
