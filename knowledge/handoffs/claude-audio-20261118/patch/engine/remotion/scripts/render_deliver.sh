#!/bin/zsh
# Полный рендер композиции → −14 LUFS → iCloud «готовые», копия в «НАТА ГОТОВЫЕ» и лёгкая 720p в «для-телефона».
# Запуск: zsh scripts/render_deliver.sh <Композиция> <имя_без_расширения> [concurrency=2] [порт=3100]
cd "$(dirname "$0")/.." && source scripts/paths.sh
ID=$1; NAME=$2; CONC=${3:-2}; PORT=${4:-3100}
X="$EXCHANGE"
OUT="$RENDERS"; RAW="$OUT/_raw-$NAME.mp4"
python3 ../../tools/heat_guard.py --wait --final  # t-heat-guard 15.11: зарядка, без перегрева, один рендер
npx remotion render "$ID" "$RAW" --port=$PORT --concurrency=$CONC --timeout=600000 || exit 1
ffmpeg -v error -y -i "$RAW" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v copy -c:a aac -b:a 192k "$OUT/$NAME.mp4" || exit 1
# 18.11 t-mono-audio: звук только в одно ухо не выдаём (код 3 — можно исправить: audio_channels.py fix, 4 — смешанный случай, решает человек)
.venv/bin/python ../../engine/factory/audio_channels.py check "$OUT/$NAME.mp4" || { echo "ЗВУК В ОДНО УХО: $OUT/$NAME.mp4 не выдан, сырой файл $RAW оставлен"; exit 3; }
rm -f "$RAW"
cp "$OUT/$NAME.mp4" "$X/готовые/$NAME.mp4"; cp "$OUT/$NAME.mp4" "$OUT/НАТА ГОТОВЫЕ/"
mkdir -p "$X/для-телефона"; ffmpeg -v error -y -i "$OUT/$NAME.mp4" -vf scale=720:-2 -c:v libx264 -crf 25 -preset fast -c:a aac -b:a 128k -movflags +faststart "$X/для-телефона/$NAME-720.mp4"
echo "готово: $NAME"
