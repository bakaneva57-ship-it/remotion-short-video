# Подготовка исходников «как Тенфолд» партией (6.11.2026): prep_clip (вырезы «э-э», паузы, расшифровка, лица) + цветокор → public/<код>/<клип>-grade.mp4.
# Запуск из engine/remotion: zsh scripts/tenfold_prep.sh <список.txt>   (строки «<код> <папка> <клип>»; inbox/<код>/<клип>.MOV и data/<код>/<клип>.json уже на месте)
# Пропускает готовое (есть -grade.mp4). Цветокор бесплатный, без пересвета кожи (правило 6.11): контраст, насыщенность, вибранс, резкость.
set -u
GRADE="eq=contrast=1.06:saturation=1.05,vibrance=intensity=0.12,unsharp=5:5:0.35:5:5:0.0"
while read -r code dir clip; do
  [ -z "$code" ] && continue
  out="public/$code/$clip"
  if [ -f "$out-grade.mp4" ]; then echo "есть: $code"; continue; fi
  t0=$(date +%s)
  .venv/bin/python -I scripts/prep_clip.py "$code" "$clip" '[]' < /dev/null > "public/$code/prep.log" 2>&1 || { echo "ОШИБКА prep: $code (public/$code/prep.log)"; continue; }
  ffmpeg -nostdin -v error -y -i "$out-final.mp4" -vf "$GRADE" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart "$out-grade.mp4" \
    || { echo "ОШИБКА цветокор: $code"; continue; }
  echo "готово: $code за $(( $(date +%s) - t0 )) с"
done < "$1"
