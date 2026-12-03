#!/bin/bash
# Уведомление ей на телефон (21.11, её «да»): напоминание в Apple «Напоминания», список «Завод».
# Через iCloud оно приходит на iPhone со звуком. Ничего не ставит и никуда, кроме iCloud, не шлёт.
#   tools/notify_phone.sh "Заголовок" "текст"
T="${1:-Завод}"; B="${2:-}"
/usr/bin/osascript - "$T" "$B" <<'EOF' >/dev/null 2>&1
on run argv
  set t to item 1 of argv
  set b to item 2 of argv
  tell application "Reminders"
    if not (exists list "Завод") then make new list with properties {name:"Завод"}
    tell list "Завод" to make new reminder with properties {name:t, body:b, remind me date:((current date) + 60)}
  end tell
end run
EOF
# Telegram (22.11): ключ ~/.config/factory/tg_token, чат ~/.config/factory/tg_chat
TK=~/.config/factory/tg_token; CH=~/.config/factory/tg_chat
# Фильтр (её правило 23.11, «мне нужны только выводы»): сразу в Telegram — только 🛑 (сломалось/срочно) и 🙋 (нужно её действие).
# Остальное — в буфер вечерней сводки knowledge/me/tg-digest.md, не ей. Повтор того же заголовка за 6 ч — не шлём.
URGENT=0; case "$T" in 🛑*|🙋*) URGENT=1;; esac
SEEN=~/.config/factory/tg_seen; touch "$SEEN"; KEY=$(printf %s "$T" | md5sum 2>/dev/null | cut -d' ' -f1 || printf %s "$T" | openssl md5 | cut -d' ' -f2); NOW=$(date +%s)
LAST=$(grep "^$KEY " "$SEEN" | tail -1 | cut -d' ' -f2); [ -n "$LAST" ] && [ $((NOW-LAST)) -lt 21600 ] && URGENT=0 && DUP=1
echo "$KEY $NOW" >> "$SEEN"
if [ "$URGENT" = 0 ]; then
  [ -z "$DUP" ] && echo "- $(date '+%d.%m %H:%M') — $T: $(printf %s "$B" | head -3 | tr '\n' ' ')" >> "$HOME/content-factory/knowledge/me/tg-digest.md"
  echo "$(date '+%d.%m %H:%M') в сводку (не срочно): $T" >> ~/Library/Logs/content-factory/notify.log; exit 0
fi
if [ -s "$TK" ] && [ -s "$CH" ]; then
  curl -s -m 15 "https://api.telegram.org/bot$(cat "$TK")/sendMessage" --data-urlencode "chat_id=$(cat "$CH")" --data-urlencode "parse_mode=HTML" --data-urlencode "text=<b>$T</b>

$B" >/dev/null
fi
echo "$(date '+%d.%m %H:%M') уведомление: $T — $B" >> ~/Library/Logs/content-factory/notify.log
