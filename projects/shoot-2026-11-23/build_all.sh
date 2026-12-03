#!/bin/zsh
# Сборка 4 роликов съёмки 23.11 — запускать из любой папки
set -e

HOME_DIR="$HOME/content-factory"
SRC="$HOME_DIR/projects/dadaria-reels/media/2026-11-23-исходники"
PROGRESS="$HOME_DIR/knowledge/queue/progress/монтаж-съёмка-23-11.md"
OUT="$HOME/Movies/Ролики/ЧЕРНОВИКИ/нарезка"
PYTHON="$HOME_DIR/engine/remotion/.venv/bin/python"

log() {
  echo "$(date +'%H:%M') — $1" | tee -a "$PROGRESS"
}

log "▶ build_all.sh запущен"

# ── Шаг 0: concat reel4 ───────────────────────────────────────
if [ ! -f "$SRC/reel4-block.mp4" ]; then
  log "concat reel4 (0972+0975+0976)..."
  cat > /tmp/reel4-concat.txt << 'EOF'
file '/Users/darabakaneva/content-factory/projects/dadaria-reels/media/2026-11-23-исходники/IMG_0972.mp4'
file '/Users/darabakaneva/content-factory/projects/dadaria-reels/media/2026-11-23-исходники/IMG_0975.mp4'
file '/Users/darabakaneva/content-factory/projects/dadaria-reels/media/2026-11-23-исходники/IMG_0976.mp4'
EOF
  ffmpeg -v error -y -f concat -safe 0 -i /tmp/reel4-concat.txt -c copy "$SRC/reel4-block.mp4"
  log "reel4-block.mp4 готов"
else
  log "reel4-block.mp4 уже есть, пропускаем"
fi

# ── Шаг 1: Рилс 1 «1,5 млн» ──────────────────────────────────
log "▶ Рилс 1 «1,5 млн» — начинаю сборку..."
ETOT_DRAFT=1 "$PYTHON" "$HOME_DIR/tools/etot_build.py" shoot-23-11-r1 1 0 200
R1="$OUT/нарезка-shoot-23-11-r1-01-ЭТОТ.mp4"
if [ -f "$R1" ]; then
  log "✅ Рилс 1 собран: $R1"
  cd "$HOME_DIR"
  bash tools/factory video draft "$R1" \
    --video "video:dadaria-reels/yujisi-11-1-5-mln" \
    --title "Запустила на 1,5 млн — 3 вещи зря" \
    --style "yujisi" --version "черновик 1" --no-check && log "Рилс 1 → Студия ✅"
else
  log "❌ Рилс 1 НЕ найден — ошибка сборки"
fi

# ── Шаг 2: Рилс 2 «Нейросеть вместо команды» ─────────────────
log "▶ Рилс 2 «Нейросеть вместо команды» — начинаю сборку..."
ETOT_DRAFT=1 "$PYTHON" "$HOME_DIR/tools/etot_build.py" shoot-23-11-r2 1 0 200
R2="$OUT/нарезка-shoot-23-11-r2-01-ЭТОТ.mp4"
if [ -f "$R2" ]; then
  log "✅ Рилс 2 собран: $R2"
  cd "$HOME_DIR"
  bash tools/factory video draft "$R2" \
    --video "video:dadaria-reels/yujisi-12-neuroset-komanda" \
    --title "Нейросеть вместо команды за 50к/мес" \
    --style "yujisi" --version "черновик 1" --no-check && log "Рилс 2 → Студия ✅"
else
  log "❌ Рилс 2 НЕ найден — ошибка сборки"
fi

# ── Шаг 3: Рилс 3 «Почему снимать стало сложно» ──────────────
log "▶ Рилс 3 «Почему снимать стало сложно» — начинаю сборку..."
ETOT_DRAFT=1 "$PYTHON" "$HOME_DIR/tools/etot_build.py" shoot-23-11-r3 1 0 200
R3="$OUT/нарезка-shoot-23-11-r3-01-ЭТОТ.mp4"
if [ -f "$R3" ]; then
  log "✅ Рилс 3 собран: $R3"
  cd "$HOME_DIR"
  bash tools/factory video draft "$R3" \
    --video "video:dadaria-reels/yujisi-13-pochemu-slozhno" \
    --title "Почему снимать контент стало так сложно" \
    --style "yujisi" --version "черновик 1" --no-check && log "Рилс 3 → Студия ✅"
else
  log "❌ Рилс 3 НЕ найден — ошибка сборки"
fi

# ── Шаг 4: Рилс 4 «5 аккаунтов заблокировали» ────────────────
log "▶ Рилс 4 «5 аккаунтов заблокировали» — начинаю сборку..."
ETOT_DRAFT=1 "$PYTHON" "$HOME_DIR/tools/etot_build.py" shoot-23-11-r4 1 0 200
R4="$OUT/нарезка-shoot-23-11-r4-01-ЭТОТ.mp4"
if [ -f "$R4" ]; then
  log "✅ Рилс 4 собран: $R4"
  cd "$HOME_DIR"
  bash tools/factory video draft "$R4" \
    --video "video:dadaria-reels/yujisi-14-blokirovki" \
    --title "5 аккаунтов заблокировали — что я сделала" \
    --style "yujisi" --version "черновик 1" --no-check && log "Рилс 4 → Студия ✅"
else
  log "❌ Рилс 4 НЕ найден — ошибка сборки"
fi

log "🏁 build_all.sh завершён"
