#!/bin/zsh
# Пересобирает видео для Remotion из исходников в inbox/slezy:
#   public/s<номер>.mp4 (H.264, 1080x1920, 30 к/с) и public/s<номер>-cut.mp4 (без пауз).
# Нужно, если эти файлы были удалены для освобождения места. Субтитры (public/*.json) хранятся отдельно.
# Запуск из корня проекта: zsh scripts/rebuild_media.sh
cd "$(dirname "$0")/.."
NAMES=(8343 8344 8345 8347 8348 8349)
for n in $NAMES; do
  ffmpeg -v error -y -i inbox/slezy/IMG_$n.MOV -map 0:v:0 -map 0:a:0 \
    -c:v libx264 -crf 20 -pix_fmt yuv420p -r 30 -c:a aac public/s$n.mp4
  echo "s$n.mp4 готов"
done
python3 -I scripts/make_cuts.py s8343 s8344 s8345 s8347 s8348 s8349 video video2
