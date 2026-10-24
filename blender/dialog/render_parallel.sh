#!/bin/zsh
# Быстрый рендер: кадры делят N процессов Blender, потом одна сборка ffmpeg.
# Использование: ./render_parallel.sh [ПАПКА_ВЫВОДА] [N=2]
# ПАПКА_ВЫВОДА по умолчанию ~/Movies/blender-dialog-work (НЕ на Рабочем столе: iCloud выгружает файлы и всё виснет).
HERE="${0:A:h}"
OUT="${1:-$HOME/Movies/blender-dialog-work}"
N="${2:-2}"
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$OUT/frames"; rm -f "$OUT"/frames/f_*.jpg(N)
TOTAL=$(python3 -c "import json;print(round(json.load(open('$HERE/timing.json'))['total']*30)+1)")
CHUNK=$(( (TOTAL + N - 1) / N ))
for i in $(seq 0 $((N-1))); do
  A=$(( i*CHUNK + 1 )); B=$(( (i+1)*CHUNK )); [ $B -gt $TOTAL ] && B=$TOTAL
  "$BLENDER" -b -P "$HERE/create_dialogue.py" -- --frames $A-$B --frames-dir "$OUT/frames" --out "$OUT" > "$OUT/render_$i.log" 2>&1 &
done
wait
COUNT=$(ls "$OUT"/frames/f_*.jpg | wc -l | tr -d ' ')
echo "кадров: $COUNT из $TOTAL"
[ "$COUNT" -eq "$TOTAL" ] || { echo "НЕ ВСЕ КАДРЫ, смотри $OUT/render_*.log"; exit 1; }
ffmpeg -v error -y -framerate 30 -i "$OUT/frames/f_%04d.jpg" -i "$HERE/аудио/dialogue_audio.wav" -t $(python3 -c "import json;print(json.load(open('$HERE/timing.json'))['total'])") \
  -c:v libx264 -pix_fmt yuv420p -crf 16 -c:a aac -b:a 192k "$OUT/blender.mp4" && echo "готово: $OUT/blender.mp4"
