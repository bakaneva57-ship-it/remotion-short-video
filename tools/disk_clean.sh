#!/bin/zsh
# Чистка ТОЛЬКО пересоздаваемых кэшей (её разрешение 20.11: «можешь сам удалять кэши программ и установщиков»).
# Ролики, проекты, Базу, Загрузки не трогает. Запуск: tools/disk_clean.sh [--if-below ГБ]
min=${2:-0}
free_gb() { df -g / | tail -1 | awk '{print $4}'; }
if [ "$1" = "--if-below" ] && [ "$(free_gb)" -ge "$min" ]; then exit 0; fi
before=$(df -m / | tail -1 | awk '{print $4}')
for p in "$HOME/.cache/huggingface" "$HOME/.cache/uv" "$HOME/.cache/pip" "$HOME/.npm/_cacache" \
         "$HOME/Library/Caches/pip" "$HOME/Library/Caches/Homebrew" "$HOME/Library/Caches/ms-playwright" \
         "$HOME/Library/Caches/com.apple.dt.Xcode" "$HOME/Library/Caches/node-gyp" "$HOME/Library/Caches/Google/Chrome/Default/Cache" \
         "$HOME/Library/Caches/remotion" "$HOME/Library/Caches/yarn" "$HOME/Library/Caches/pnpm"; do
  [ -e "$p" ] && rm -rf "$p"
done
find /private/tmp/claude-501 -mindepth 2 -maxdepth 2 -type d -mtime +2 -exec rm -rf {} + 2>/dev/null
after=$(df -m / | tail -1 | awk '{print $4}')
echo "$(date '+%F %T') свободно было ${before} МБ, стало ${after} МБ" | tee -a "$HOME/Library/Logs/content-factory/disk.log"
