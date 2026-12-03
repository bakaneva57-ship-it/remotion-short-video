#!/bin/bash
# Сторож партии ЮДЖИСИ до 11:00 21.11: монтаж не идёт, а ролики не готовы → перезапуск (после лимита, сбоя, перезагрузки).
cd ~/content-factory
[ "$(date +%Y%m%d%H)" -ge 2026112118 ] && exit 0
pgrep -f yujisi_batch.sh >/dev/null && exit 0
R=$HOME/Movies/"Ролики"; miss=0
# 22.11 не поднимать тревогу, если ролик уже одобрен в Студии
for n in 5 6 7 8 9 10; do
  ls "$R"/ЧЕРНОВИКИ/юджиси-$n-*черновик*.mp4 >/dev/null 2>&1 \
    || engine/remotion/.venv/bin/python tools/is_approved.py "yujisi-$n" 2>/dev/null \
    || miss=1
done
[ $miss = 1 ] && { echo "$(date) сторож: перезапуск" >> $HOME/Library/Logs/content-factory/yujisi-batch.log; exec tools/yujisi_batch.sh >/dev/null 2>&1; }  # exec: launchd убивал фоновых детей после выхода сторожа
