#!/bin/bash
# Ролик по рецепту ЮДЖИСИ кодом (24.11, её «сделай как видишь сам»): речь режет только код, стиль и вставки — из montage.json
# (вставки привязаны к фразам), проверка речи встроена в сборку. Без Claude. ~10–15 мин на ролик.
# Использование: tools/recipe_reel.sh <источник> <№> <video:проект/ролик> "<версия>"
set -e; cd ~/content-factory; renice -n 15 -p $$ >/dev/null 2>&1  # 24.11: Студия отвечает первой, рендер — фоном
SRC=$1; N=$2; VID=$3; VER=$4; P=knowledge/queue/progress/recipe-reel.md; PY=engine/remotion/.venv/bin/python
echo "- $(date '+%d.%m %H:%M') $SRC: старт" >>$P
python3 tools/auto_edl.py "$SRC" "$N" >>$P
python3 tools/clip_edl.py "$SRC" "$N" >>$P
RENDERS=${RENDERS:-$(python3 -c "import sys;sys.path.insert(0,'engine/remotion/scripts');import paths;print(paths.RENDERS)")}
B="$RENDERS/ЧЕРНОВИКИ/нарезка/нарезка-$(echo $SRC | tr A-Z a-z)-$(printf %02d $N)-вариант-Б-без-пауз.mp4"
LEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$B" | awk '{print int($1)+1}')
ETOT_DRAFT=1 $PY tools/etot_build.py "$SRC" "$N" 0 "$LEN" >>$P.log 2>&1 || { echo "- $(date '+%d.%m %H:%M') $SRC: СТОП сборки (см. $P.log)" >>$P; exit 1; }
OUT="${B%-вариант-Б-без-пауз.mp4}-ЭТОТ.mp4"  # 24.11: grep по логу давал пустой путь
PROJ="${VID#video:}"; PROJ="${PROJ%%/*}"; REEL="${VID##*/}"; PP="projects/$PROJ/videos/$REEL/PASSPORT.md"; TTL=$(head -1 "$PP" 2>/dev/null | sed "s/^# Паспорт ролика: //")  # 24.11: новый ролик требует --title
python3 tools/feedback_gate.py "$OUT" >>$P 2>&1 || { echo "- $(date '+%d.%m %H:%M') $SRC: СТОП — замок правок (tools/feedback_gate.py)" >>$P; exit 1; }  # 24.11 её «в код»
tools/factory video draft "$OUT" --video "$VID" ${TTL:+--title "$TTL"} --version "$VER" --style style:yujisi >>$P 2>&1
echo "- $(date '+%d.%m %H:%M') $SRC: готово → Студия «Мне» ($VER)" >>$P
