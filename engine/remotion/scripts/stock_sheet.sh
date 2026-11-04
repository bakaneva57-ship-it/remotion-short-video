#!/bin/zsh
# Контактный лист стоков: zsh scripts/stock_sheet.sh <папка> <префикс> <сколько>  → work/sheets/sheet-<префикс>-<ряд>.png (10 кадров в ряд, по порядку номеров)
source "$(dirname "$0")/paths.sh"; T="$WORK/sheets"; mkdir -p "$T"
d=$1; p=$2; n=$3
for i in $(seq 1 $n); do f=public/$d/st-$p$i.mp4; [ -f $f ] && ffmpeg -v error -y -ss 1 -i $f -frames:v 1 -vf "scale=170:96:force_original_aspect_ratio=decrease,pad=170:96:-1:-1" $T/sh-$p$i.png || ffmpeg -v error -y -f lavfi -i color=c=black:s=170x96 -frames:v 1 $T/sh-$p$i.png; done
for r in 0 1; do args=(); for i in $(seq $((r*10+1)) $((r*10+10))); do [ $i -le $n ] && args+=(-i $T/sh-$p$i.png); done; [ ${#args[@]} -gt 0 ] && ffmpeg -v error -y $args -filter_complex hstack=$((${#args[@]}/2)) $T/sheet-$p-$r.png; done
