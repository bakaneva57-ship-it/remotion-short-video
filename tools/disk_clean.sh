#!/bin/bash
# Еженедельная чистка диска (её «да» 24.11: «за чистку по воскресеньям… в код»). Воскресенье 04:00, launchd local.content-factory.diskclean.
# Удаляет ТОЛЬКО пересобираемое: черновики >7 дней, склейки тем topic-*.mp4 >7 дней, кэши браузеров/обновлятора, кэш Remotion.
# НЕ трогает: ЧИСТОВЫЕ, исходники IMG_*, Базу, одобренные ролики, Загрузки. Отчёт — knowledge/me/disk-clean.log.
# Плюс: выгружает из диска папки, уже залитые в iCloud-архив (brctl evict). --dry = только показать.
cd ~/content-factory; DRY=$1; LOG=knowledge/me/disk-clean.log
R=$(python3 -c "import sys;sys.path.insert(0,'engine/remotion/scripts');import paths;print(paths.RENDERS)")
before=$(df -g / | awk 'NR==2{print $4}')
del(){ if [ "$DRY" = "--dry" ]; then echo "  был бы удалён: $1"; else rm -rf "$1"; fi; }
find "$R/ЧЕРНОВИКИ" -type f -mtime +7 2>/dev/null | while read f; do del "$f"; done
find projects/*/media -name 'topic-*.mp4' -mtime +7 2>/dev/null | while read f; do del "$f"; done
for c in ~/Library/Caches/Yandex ~/Library/Caches/com.google.antigravity-ide.ShipIt ~/Library/Caches/Google engine/remotion/node_modules/.cache; do [ -d "$c" ] && del "$c"; done
A=~/Library/Mobile\ Documents/com~apple~CloudDocs/content-factory-архив
[ "$DRY" != "--dry" ] && [ -d "$A" ] && find "$A" -type f -exec brctl evict {} \; >/dev/null 2>&1
after=$(df -g / | awk 'NR==2{print $4}')
echo "- $(date '+%d.%m %H:%M') чистка${DRY:+ (проверка)}: свободно было ${before} ГБ → стало ${after} ГБ" >> $LOG
[ "$after" -lt 10 ] && echo "- ⚠ после чистки меньше 10 ГБ — нужен перенос в iCloud-архив (её решение)" >> $LOG
exit 0
