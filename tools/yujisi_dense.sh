#!/bin/bash
# ЮДЖИСИ №1–4: плотность вставок до стиля (21.11). Ждёт конца yujisi_batch.sh, чтобы рендеры не шли вместе.
echo "отключено 21.11: стоковая добивка без проверки смысла — сначала пилот новой схемы вставок"; exit 0
cd ~/content-factory
LOG=$HOME/Library/Logs/content-factory/yujisi-batch.log
R=$HOME/Movies/"Ролики"
ready() { for n in 5 6 7 8 9 10; do ls "$R"/ЧЕРНОВИКИ/юджиси-$n-*черновик*.mp4 >/dev/null 2>&1 || return 1; done; ! pgrep -f yujisi_batch.sh >/dev/null; }
until ready; do sleep 300; done  # сначала все №5–10
for p in "1 124 39" "2 56 17" "3 75 22" "4 146 40"; do set -- $p
  echo "$(date) плотность №$1" >>$LOG
  /usr/local/bin/claude -p --permission-mode auto "Ты монтажёр ЮДЖИСИ, ролик №$1 (паспорт projects/dadaria-reels/videos/yujisi-$1-*/PASSPORT.md, montage.json в projects/dadaria-reels/media/clip-inserts/yuj$1/). Работай по CLAUDE.md. Задача одна: довести число вставок-картинок до плотности стиля, около $3 на ролик (сейчас меньше). Добавляй по смыслу слов, ≥400 px, ≥3 с, без повторов, не на лицо и не на подписи. Речь, паузы (tools/gap_trim.py, voice_gaps = 0), шрифт и длину ~$2 с не менять. Сборка: ETOT_DRAFT=1 engine/remotion/.venv/bin/python tools/etot_build.py yuj$1 <№ как в паспорте> 0 <длина>. Кадры проверь глазами, сохрани следующей версией черновика рядом с прежней, обнови Студию (новая версия того же ролика) и паспорт, строка в CHANGELOG, commit только своих файлов. Без трат, установок, удалений, публикаций." >>$LOG 2>&1
done
