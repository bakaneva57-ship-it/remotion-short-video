#!/bin/zsh
# Расшифровать все исходники съёмки 23.11 через GigaAM
set -e
VENV=/Users/darabakaneva/content-factory/engine/remotion/.venv/bin/python
SCRIPT=/Users/darabakaneva/content-factory/engine/remotion/scripts/gigaam_transcribe.py
SRC=/Users/darabakaneva/content-factory/projects/shoot-2026-11-23/src
OUT=/Users/darabakaneva/content-factory/projects/shoot-2026-11-23/captions
PROGRESS=/Users/darabakaneva/content-factory/knowledge/queue/progress/монтаж-съёмка-23-11.md

mkdir -p "$OUT"

for f in "$SRC"/IMG_*.MOV; do
  name=$(basename "$f" .MOV)
  json="$OUT/$name.json"
  if [ -f "$json" ]; then
    echo "уже есть: $name"
    continue
  fi
  echo "$(date '+%H:%M') — расшифровка $name..."
  $VENV "$SCRIPT" "$f" "$json" && \
    echo "$(date '+%H:%M') — расшифровка $name готова" >> "$PROGRESS"
done

echo "$(date '+%H:%M') — ВСЕ РАСШИФРОВКИ ГОТОВЫ — $OUT" >> "$PROGRESS"
echo "DONE"
