#!/bin/zsh
# Сторож диска (её просьба 22.11): <15 ГБ — чистит сам кэши и дубли/старые черновики; если всё ещё <10 ГБ — уведомление со списком крупного на удаление.
cd ~/content-factory
free=$(df -g / | tail -1 | awk '{print $4}')
[ "$free" -ge 15 ] && exit 0
tools/disk_clean.sh; tools/disk_free.sh
free=$(df -g / | tail -1 | awk '{print $4}')
if [ "$free" -lt 5 ]; then
  big=$(du -sh "$(python3 -c "import sys;sys.path.insert(0,'engine/remotion/scripts');import paths;print(paths.RENDERS)")"/ЧЕРНОВИКИ ~/Downloads renders ~/Library/Caches 2>/dev/null | sort -rh | head -4 | awk '{n=$2; sub(".*/","",n); printf "▪️ %s — <b>%s</b>\n", n, $1}')
  tools/notify_phone.sh "🛑 Mac почти заполнен: ${free} ГБ" "Мусор (кэши, дубли из Загрузок) я уже убрал сам — это безопасно.

<b>Самое тяжёлое сейчас:</b>
${big}
<blockquote>Сам я это НЕ удаляю. Отвечать «да» в боте не нужно — бот ничего не удаляет. Напиши Claude на ноуте «разбери место», он покажет список по файлам, и удалим только то, что ты отметишь. Готовые ролики не трогаем никогда.</blockquote>"
  echo "$(date '+%F %T') ${free} ГБ: $big" > knowledge/queue/STATUS-disk.md
fi
