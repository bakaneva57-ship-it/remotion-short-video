#!/bin/bash
# Переделка партии 24.11 (её правки 24.11): сборка по одному после подготовки montage/edl агентом s24-rework.
cd ~/content-factory; P=knowledge/queue/progress/s24-rework.md; PY=engine/remotion/.venv/bin/python
S=projects/dadaria-reels/media/2026-11-24-исходники/topics.json
slug(){ python3 -c "import json;print([t['slug'] for t in json.load(open('$S')) if t['n']==$1][0])"; }
for n in 3 1 2 4 9 10 12; do
  V=video:dadaria-reels/s24-$(printf %02d $n)-$(slug $n)
  echo "- $(date +%H:%M) старт t$n" >> $P
  if [ $n = 3 ]; then
    python3 tools/clip_edl.py shoot-24-11-t3 1 >>$P && R=$(python3 -c "import sys;sys.path.insert(0,'engine/remotion/scripts');import paths;print(paths.RENDERS)") \
    && B="$R/ЧЕРНОВИКИ/нарезка/нарезка-shoot-24-11-t3-01-вариант-Б-без-пауз.mp4" && L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$B" | awk '{print int($1)+1}') \
    && ETOT_DRAFT=1 $PY tools/etot_build.py shoot-24-11-t3 1 0 $L >>$P.log 2>&1 \
    && tools/factory video draft "${B%-вариант-Б-без-пауз.mp4}-ЭТОТ.mp4" --video $V --version "черновик 2" --style style:yujisi </dev/null >>$P 2>&1 \
    && echo "- $(date +%H:%M) t3 ✓ → Студия «Мне»" >> $P || echo "- $(date +%H:%M) t3 СТОП" >> $P
  else
    tools/recipe_reel.sh shoot-24-11-t$n 1 $V "черновик 2" </dev/null && echo "- $(date +%H:%M) t$n ✓ → Студия «Мне»" >> $P || echo "- $(date +%H:%M) t$n СТОП" >> $P
  fi
done
