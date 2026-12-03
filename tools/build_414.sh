#!/bin/bash
# 27.11: сборка 14 роликов Codex 414 (правки 27.11) по его HANDOFF: etot_build на готовой базе, без recipe_reel поверх.
cd ~/content-factory; renice -n 15 -p $$ >/dev/null 2>&1
P=knowledge/queue/progress/build-414.md; PY=engine/remotion/.venv/bin/python; N="$(python3 -c "import sys;sys.path.insert(0,'engine/remotion/scripts');import paths;print(paths.RENDERS)")/ЧЕРНОВИКИ/нарезка"; C=projects/dadaria-reels/media/clip-inserts
for S in ${@:-shoot-24-11-t1 shoot-24-11-t2 shoot-24-11-t4 shoot-24-11-t7 shoot-24-11-t9 shoot-24-11-t10 shoot-24-11-t11 shoot-24-11-t12 shoot-25-11-t1 shoot-25-11-t2 shoot-25-11-t2-tk shoot-25-11-t3-yf ochki-danang shoot-24-11-t3}; do
  T=$(echo $S | tr A-Z a-z); B="$N/нарезка-$T-01-вариант-Б-без-пауз.mp4"; X=""
  [ -f "$B" ] || cp -n "$C/$S/01/v1/$(basename "$B")" "$B" 2>/dev/null  # 27.11: база пропала из ЧЕРНОВИКОВ — берём копию проекта
  if [ -f $C/$S/01/правки-27.11/base.mp4 ]; then  # отдельная база Codex: старую сохраняем рядом, не удаляем
    cp -n "$B" "${B%.mp4}.до-правок-27.11.mp4"; cp -n $C/$S/01/words.json $C/$S/01/words.до-правок-27.11.json
    cp $C/$S/01/правки-27.11/base.mp4 "$B"; cp $C/$S/01/правки-27.11/words.json $C/$S/01/words.json; X="ETOT_SKIP_SPEECH_CHECK=1"
  fi
  LEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$B" | awk '{print int($1)+1}')
  echo "- $(date '+%d.%m %H:%M') $S: старт ($LEN с)" >>$P
  if env $X $PY tools/etot_build.py "$S" 1 0 "$LEN" >>$P.log 2>&1; then
    F="$N/нарезка-$T-01-ЭТОТ.mp4"
    echo "- $(date '+%d.%m %H:%M') $S: собран → $F" >>$P
    python3 tools/verify_ready.py "$F" >>$P 2>&1 && echo "  verify ок" >>$P || echo "  verify НЕ прошёл" >>$P
  else echo "- $(date '+%d.%m %H:%M') $S: СТОП (см. $P.log)" >>$P; fi
done
echo "- $(date '+%d.%m %H:%M') ВСЕ: конец" >>$P
