#!/bin/bash
# Монтаж ЮДЖИСИ №5–10 вне чата (21.11): по одному ролику на процесс claude -p, обрыв чата не останавливает.
cd ~/content-factory
R=$HOME/Movies/"Ролики"
LOG=$HOME/Library/Logs/content-factory/yujisi-batch.log
for n in ${@:-5 6 7 8 9 10}; do
  ls "$R"/ЧЕРНОВИКИ/юджиси-$n-*черновик*.mp4 >/dev/null 2>&1 && { echo "$(date) №$n уже есть, пропуск" >>$LOG; continue; }
  echo "$(date) старт №$n" >>$LOG
  /usr/local/bin/claude -p --permission-mode auto "Ты монтажёр партии ЮДЖИСИ, ролик №$n. Работай по CLAUDE.md. Повтори рецепт готовых №3 и №4: паспорта projects/dadaria-reels/videos/yujisi-3-anthropic/PASSPORT.md и yujisi-4-studio, стиль knowledge/styles/yujisi.md, правила партии в knowledge/sessions/HANDOFF-2026-11-21-ночь.md (вся речь и концовка, резать только повторы, э-э и паузы; вставки-картинки по смыслу ≥400 px, ≥3 с, без повторов и плотно; субтитры без отскока; voice_gaps = 0). Шаги: 1) исходник projects/dadaria-reels/media/2026-11-20-исходники/$n/ → слова GigaAM в words/ (как у остальных) → spec$n.json → make_source_v2.py → $n-source.mp4; 2) clip-inserts/yuj$n/01/montage.json (заголовок по смыслу, stickers по смыслу из стока или её галереи tools/photos_find.py, без трат денег); 3) ETOT_DRAFT=1 engine/remotion/.venv/bin/python tools/etot_build.py yuj$n 1 0 <длина>; 4) скопировать в папку черновиков (RENDERS/ЧЕРНОВИКИ)/юджиси-$n-<тема>-черновик.mp4; 5) проверить кадры и паузы, исправить; 6) паспорт projects/dadaria-reels/videos/yujisi-$n-<тема>/PASSPORT.md и регистрация в Студии (стиль ЮДЖИСИ, как №3–4, tools/factory video draft); 7) строка в CHANGELOG, git commit только своих файлов. Чужие ролики №1–4 не трогать. Без трат, установок, удалений, публикаций." >>$LOG 2>&1
  echo "$(date) конец №$n код $?" >>$LOG
done
