#!/bin/bash
# Пакетный рендер уникализированных версий.
# Запуск: bash tools/render_uniq_batch.sh [yuj1 yuj2 yuj3 yuj8 yuj10]
# Пишет прогресс в knowledge/queue/progress/уникализация-разбор.md и LOG.
set -euo pipefail

H=$HOME/content-factory
LOG=$HOME/Library/Logs/content-factory/render-uniq-batch.log
PROG=$H/knowledge/queue/progress/уникализация-разбор.md
REM=$H/engine/remotion
RENDERS=$(python3 "$H/engine/remotion/scripts/paths.py" | sed -n "s/^RENDERS=//p")
OUT=$RENDERS/ЧЕРНОВИКИ/уникализация
PORT=3410
CRF=23

mkdir -p "$OUT" "$(dirname "$LOG")"
# Remotion должен запускаться из папки движка
cd "$REM" || { echo "Ошибка: нет $REM"; exit 1; }
log() { echo "$(date '+%d.%m %H:%M') $*" | tee -a "$LOG"; }
prog() { echo "$(date '+%H:%M') — $*" >> "$PROG"; }

CLIPS=("${@:-yuj1 yuj2 yuj3 yuj8 yuj10}")
[ $# -eq 0 ] && CLIPS=(yuj1 yuj2 yuj3 yuj8 yuj10)

TOTAL=$(( ${#CLIPS[@]} * 3 ))
DONE=0
FAIL=0

log "=== Старт пакетного рендера: ${CLIPS[*]} (${TOTAL} файлов) ==="
prog "Шаг 4 начат: рендер ${TOTAL} версий для ${CLIPS[*]}"

for CLIP in "${CLIPS[@]}"; do
  CI=$H/projects/dadaria-reels/media/clip-inserts/$CLIP/01
  for V in v1 v2 v3; do
    PROPS=$CI/props-uniq-$V.json
    MP4=$OUT/$CLIP-$V.mp4
    if [ -f "$MP4" ]; then
      log "пропускаю $CLIP-$V (уже есть)"
      DONE=$((DONE+1))
      continue
    fi
    if [ ! -f "$PROPS" ]; then
      log "ОШИБКА: нет $PROPS — сначала python3 tools/uniq_variants.py $CLIP"
      FAIL=$((FAIL+1))
      continue
    fi
    log "рендер $CLIP-$V ($((DONE+1))/$TOTAL)…"
    if npx remotion render Etot-Clip "$MP4" \
        "--props=$PROPS" "--concurrency=2" "--port=$PORT" \
        "--crf=$CRF" "--timeout=600000" \
        --log=verbose >> "$LOG" 2>&1; then
      DONE=$((DONE+1))
      log "✓ $CLIP-$V → $MP4"
      prog "$CLIP-$V готов → $MP4"
    else
      FAIL=$((FAIL+1))
      log "✗ ОШИБКА $CLIP-$V"
      prog "$CLIP-$V ОШИБКА — смотри $LOG"
    fi
    # Извлечь обложку
    COVER=$OUT/$CLIP-$V-cover.jpg
    ffmpeg -y -ss 1.5 -i "$MP4" -vframes 1 -q:v 2 "$COVER" >> "$LOG" 2>&1 && \
      log "  обложка: $COVER" || log "  обложка: не удалось"
  done
done

log "=== Готово: $DONE/${TOTAL}, ошибок: $FAIL ==="
prog "Рендер завершён: $DONE/${TOTAL} файлов, $FAIL ошибок"
[ $FAIL -eq 0 ] && prog "Шаг 4 ГОТОВО — смотреть $OUT/"
