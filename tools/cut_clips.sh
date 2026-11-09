#!/bin/bash
# Простая нарезка YouTube-момента в 9:16 (полный кадр + размытый фон), без стиля. Использование: tools/cut_clips.sh <видео> <папка-вывода> <№:от:до>...
V="$1"; O="$2"; shift 2; mkdir -p "$O"
for s in "$@"; do IFS=: read n a b <<<"$s"; d=$((b-a))
  ffmpeg -v error -y -ss "$a" -t "$d" -i "$V" -filter_complex "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2" -c:v libx264 -crf 20 -preset fast -c:a aac -b:a 160k -movflags +faststart "$O/нарезка-$(printf %02d $n).mp4" && echo "готово $n"
done
