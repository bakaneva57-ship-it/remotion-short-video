#!/bin/bash
# ЮДЖИСИ: переделка вставок по схеме пилота «Вайбкодинг» (21.11) — по одному claude -p на ролик, бриф с её правками обязателен.
cd ~/content-factory
LOG=$HOME/Library/Logs/content-factory/yujisi-redo.log
CI=projects/dadaria-reels/media/clip-inserts
for n in ${@:-1 3 4 5 6 7 8 10 9}; do
  vid=$(ls -d projects/dadaria-reels/videos/yujisi-$n-* 2>/dev/null | head -1 | xargs -n1 basename 2>/dev/null)
  [ -z "$vid" ] && { echo "$(date) №$n нет паспорта, пропуск" >>$LOG; continue; }
  [ -f "$CI/yuj$n/.redo-done" ] && { echo "$(date) №$n уже переделан" >>$LOG; continue; }
  last=$(ls -d $CI/yuj$n/0* | tail -1); next=$(printf "%02d" $((10#$(basename $last)+1)))
  brief=$(python3 tools/montage_brief.py video:dadaria-reels/$vid style:yujisi)
  echo "$(date) старт №$n ($vid) из $(basename $last) в $next" >>$LOG
  /usr/local/bin/claude -p --permission-mode auto "Ты монтажёр ЮДЖИСИ, ролик $vid. Работай по CLAUDE.md. ПЕРВЫМ делом прочитай бриф $brief — там её правки к стилю и к этому ролику и её примеры да/нет; выполнить ВСЕ её заметки к ролику. Образец, который принят как метод: $CI/yuj2/03/montage.json (поле why у каждой вставки) и CHANGELOG 21.11 «пилот вставок». Задача: скопировать $last в $CI/yuj$n/$next (без status.json) и заново поставить stickers: на мысль фразы по words.json; мемы через engine/remotion/scripts/meme_fetch.py в scratch-папку, контактный лист кадров ffmpeg, ОТКРЫТЬ лист и выбрать глазами; её рефы/скрины из других clip-inserts можно; сток только последним; у каждой вставки поле why «фраза → что на картинке»; без повторов; пустое место лучше вставки мимо; заголовок не перекрывать (title_to). Остальное (резка речи, шрифт) — только если этого требует её заметка в брифе. Сборка: ETOT_DRAFT=1 engine/remotion/.venv/bin/python tools/etot_build.py yuj$n $((10#$next)) 0 <длина исходника>; затем кадры ffmpeg на середине каждой вставки — проверить глазами совпадение со словом субтитра, исправить. Копия в папку черновиков (RENDERS/ЧЕРНОВИКИ)/юджиси-$n-<тема>-черновик-мемы.mp4; tools/factory video draft <файл> --video video:dadaria-reels/$vid --style style:yujisi --version 'черновик — вставки по смыслу (схема пилота)'. Строка в knowledge/CHANGELOG.md, commit только своих файлов, затем touch $CI/yuj$n/.redo-done. Без трат денег, установок, удалений, публикаций; ей вопросов не задавать." >>$LOG 2>&1
  echo "$(date) конец №$n код $?" >>$LOG
done
