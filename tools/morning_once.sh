#!/bin/bash
# Разовые утренние напоминания ей в Telegram (24.11): строки из knowledge/me/morning-once.txt уходят в 09:00 и файл очищается.
cd ~/content-factory; f=knowledge/me/morning-once.txt
[ -s "$f" ] || exit 0
{ echo "🙋 Нужно твоё действие сегодня:"; cat "$f"; } | /usr/bin/python3 tools/tg_send.py && : > "$f"
