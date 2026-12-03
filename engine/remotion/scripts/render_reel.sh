#!/bin/zsh
# Рендер ролика и выравнивание громкости до -14 LUFS (стандарт соцсетей).
# Запуск из корня проекта: zsh scripts/render_reel.sh <id_композиции> <имя_файла_без_расширения>
# Результат: ~/Movies/Ролики/<имя>.mp4 (вне iCloud). Studio на порту 3000 не мешает: рендер идёт на 3100.
cd "$(dirname "$0")/.." && source scripts/paths.sh
ID=$1; NAME=$2
OUT="$RENDERS"; mkdir -p "$OUT"
RAW="$OUT/_raw-$NAME.mp4"
python3 ../../tools/heat_guard.py --wait  # t-heat-guard 15.11: зарядка, без перегрева, один рендер
npx remotion render "$ID" "$RAW" --port=3100 --concurrency=2 --timeout=600000 || exit 1
ffmpeg -v error -y -i "$RAW" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:v copy -c:a aac -b:a 192k "$OUT/$NAME.mp4" || exit 1
# t-mono-audio 30.11: проверка каналов мастера; raw остаётся до прохождения gate
.venv/bin/python3 ../factory/audio_channels.py check "$OUT/$NAME.mp4" || { echo "АУДИО: односторонний звук в «$NAME.mp4»; исходник: $RAW" >&2; exit 4; }
rm -f "$RAW"
echo "готово: $OUT/$NAME.mp4"
