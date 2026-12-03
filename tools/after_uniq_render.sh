#!/bin/bash
# Пост-рендер уникализации: проверка, SSIM, обложки, re-рендер yuj1-v1 (23.11)
set -uo pipefail

H=$HOME/content-factory
# Пути только через paths.py (правило дома)
eval "$(python3 "$H/engine/remotion/scripts/paths.py")"
LOG=$HOME/Library/Logs/content-factory/render-uniq-batch.log
PROG=$H/knowledge/queue/progress/уникализация-разбор.md
REM=$ENGINE
OUT=$RENDERS/ЧЕРНОВИКИ/уникализация
CLIPS=(yuj1 yuj2 yuj3 yuj8 yuj10)
PORT=3410

cd "$REM" || { echo "нет $REM"; exit 1; }
log() { echo "$(date '+%d.%m %H:%M') $*" | tee -a "$LOG"; }
prog() { echo "$(date '+%H:%M') — $*" >> "$PROG"; }

# 1. Re-рендер yuj1-v1 (был с неправильным хуком)
YUJ1V1=$OUT/yuj1-v1.mp4
YUJ1V1_PROPS=$H/projects/dadaria-reels/media/clip-inserts/yuj1/01/props-uniq-v1.json
log "Re-рендер yuj1-v1 (обновлённый хук)…"
mv "$YUJ1V1" "${YUJ1V1%.mp4}-old.mp4" 2>/dev/null || true
npx remotion render Etot-Clip "$YUJ1V1" \
  "--props=$YUJ1V1_PROPS" "--concurrency=2" "--port=$PORT" \
  "--crf=23" "--timeout=600000" --log=verbose >> "$LOG" 2>&1 && \
  log "✓ yuj1-v1 (re-рендер)" || { log "✗ yuj1-v1 re-рендер FAIL"; exit 1; }

# 2. verify_ready.py для всех 15 файлов
log "=== verify_ready.py ==="
FAIL=0
for C in "${CLIPS[@]}"; do
  for V in v1 v2 v3; do
    F=$OUT/$C-$V.mp4
    result=$(cd $H && python3 tools/verify_ready.py "$F" 2>&1)
    echo "$result" | tee -a "$LOG"
    echo "$result" | grep -q "НЕ ГОТОВО" && FAIL=$((FAIL+1))
  done
done
prog "verify_ready: $FAIL ошибок из 15"
[ $FAIL -gt 0 ] && prog "ЕСТЬ НЕ ГОТОВО — проверь лог $LOG" && exit 1

# 3. Обложки (кадр 1.5 с) для всех файлов
log "=== Извлечение обложек ==="
for C in "${CLIPS[@]}"; do
  for V in v1 v2 v3; do
    F=$OUT/$C-$V.mp4
    COVER=$OUT/$C-$V-cover.jpg
    ffmpeg -y -ss 1.5 -i "$F" -vframes 1 -q:v 2 "$COVER" >> "$LOG" 2>&1 && \
      log "  обложка: $C-$V-cover.jpg" || log "  обложка: не удалось $C-$V"
  done
done

# 4. SSIM первых 3с против оригиналов
log "=== SSIM первых 3с (цель < 90%) ==="
declare -A ORIG_MAP
ORIG_MAP[yuj1]=$RENDERS/ЧИСТОВЫЕ/yujisi-1-relations.mp4
ORIG_MAP[yuj2]=$RENDERS/ЧИСТОВЫЕ/yujisi-2-vibecoding.mp4
ORIG_MAP[yuj3]=$RENDERS/ЧИСТОВЫЕ/yujisi-3-anthropic.mp4
ORIG_MAP[yuj8]=$RENDERS/ЧИСТОВЫЕ/yujisi-8-сервис-для-пар.mp4
ORIG_MAP[yuj10]=$RENDERS/ЧИСТОВЫЕ/yujisi-10-ненавидишь-камеру.mp4

SSIM_FAIL=0
for C in "${CLIPS[@]}"; do
  ORIG=${ORIG_MAP[$C]}
  if [ ! -f "$ORIG" ]; then
    log "  $C: оригинал не найден ($ORIG)"
    continue
  fi
  for V in v1 v2 v3; do
    F=$OUT/$C-$V.mp4
    SSIM=$(ffmpeg -y -i "$ORIG" -i "$F" \
      -lavfi "[0:v]trim=0:3,fps=2,scale=160:284[a];[1:v]trim=0:3,fps=2,scale=160:284[b];[a][b]ssim" \
      -f null - 2>&1 | grep "All:" | tail -1 | grep -oE "[0-9]+\.[0-9]+$")
    if [ -n "$SSIM" ]; then
      PCT=$(python3 -c "print(f'{float(\"$SSIM\")*100:.1f}')")
      OK=$( python3 -c "print('✓' if float('$SSIM') < 0.90 else '✗ ПОВТОР')")
      log "  $C-$V: SSIM=${PCT}% $OK"
      echo "${PCT}% $OK" | grep -q "ПОВТОР" && SSIM_FAIL=$((SSIM_FAIL+1))
    fi
  done
done
prog "SSIM проверка: $SSIM_FAIL из 15 выше 90% (они нужен доп правки)"

log "=== ГОТОВО ==="
prog "Шаг 4 ГОТОВО — все 15 файлов, Студия /uniq — смотреть там"
prog "ГОТОВО"
