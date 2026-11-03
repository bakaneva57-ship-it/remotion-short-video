#!/bin/zsh
# Копирует новые клипы из iCloud «Монтаж-обмен/входящие/<папка>» в inbox/<код>/ и расшифровывает (data/<код>/<клип>.json).
# Запуск: zsh scripts/sync_transcribe.sh "Третья" v3
src="$HOME/Library/Mobile Documents/com~apple~CloudDocs/Монтаж-обмен/входящие/$1"; code=$2
mkdir -p inbox/$code data/$code
for f in "$src"/*.MOV(N) "$src"/*.mov(N) "$src"/*.MP4(N); do
  n=${${f:t}%.*}
  [ -f data/$code/$n.json ] && continue
  case "$f" in *.icloud) continue;; esac
  cp "$f" inbox/$code/$n.MOV && .venv/bin/python scripts/gigaam_transcribe.py inbox/$code/$n.MOV data/$code/$n.json > /dev/null 2>&1 && echo "$n $(ffprobe -v error -show_entries format=duration -of csv=p=0 inbox/$code/$n.MOV)"
done
