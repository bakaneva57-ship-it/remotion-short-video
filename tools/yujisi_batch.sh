#!/bin/bash
# Монтаж ЮДЖИСИ №5–10 вне чата (21.11): по одному claude -p на ролик; готовые (черновик + паспорт) пропускает. Перезапускает сторож yujisi_watch.sh.
cd ~/content-factory
R=$HOME/Movies/"Ролики"
LOG=$HOME/Library/Logs/content-factory/yujisi-batch.log
for n in ${@:-5 6 7 8 9 10}; do
  # 22.11 сторож не трогает одобренное (её «нет» к переделке №7)
  if engine/remotion/.venv/bin/python tools/is_approved.py "yujisi-$n" 2>/dev/null; then
    echo "$(date) №$n одобрен в Студии, пропуск" >>$LOG; continue
  fi
  ls "$R"/ЧЕРНОВИКИ/юджиси-$n-*черновик*.mp4 >/dev/null 2>&1 && ls -d projects/dadaria-reels/videos/yujisi-$n-* >/dev/null 2>&1 && { echo "$(date) №$n готов, пропуск" >>$LOG; continue; }
  echo "$(date) старт №$n" >>$LOG
  tools/claude_job.sh "yujisi_batch-${n:-x}" "Ты монтажёр партии ЮДЖИСИ, ролик №$n. Её слова 21.11: «очень важно, чтобы вышли качественными и классными», срок 11:00 21.11. Работай по CLAUDE.md. Если в clip-inserts/yuj$n/ уже есть работа прошлого запуска — продолжай с неё, не начинай заново. Рецепт как у готовых №3 и №4: паспорта projects/dadaria-reels/videos/yujisi-3-anthropic/PASSPORT.md и yujisi-4-studio, стиль knowledge/styles/yujisi.md, правила партии knowledge/sessions/HANDOFF-2026-11-21-ночь.md, чек-лист knowledge/rules/checklist.md. Правила: вся речь и концовка, резать только повторы, э-э и паузы (tools/gap_trim.py, voice_gaps = 0); вставки-картинки по смыслу слова ≥400 px, ≥3 с, без повторов, не на лицо и не на подписи, ПЛОТНО — около одной на 3–4 с, как в стиле; субтитры без отскока, шрифт Montserrat; заголовок-хук по смыслу. Шаги: 1) исходник media/2026-11-20-исходники/$n/ → слова GigaAM в words/ → spec$n.json → make_source_v2.py → $n-source.mp4; 2) clip-inserts/yuj$n/01/montage.json, картинки из стока или её галереи tools/photos_find.py, без трат денег; 3) ETOT_DRAFT=1 engine/remotion/.venv/bin/python tools/etot_build.py yuj$n 1 0 <длина>; 4) Проверяющий и агент critic, исправить все провалы, пересобрать (до 2 кругов); 5) скопировать в папку черновиков (RENDERS/ЧЕРНОВИКИ)/юджиси-$n-<тема>-черновик.mp4; 6) паспорт projects/dadaria-reels/videos/yujisi-$n-<тема>/PASSPORT.md, регистрация в Студии (стиль ЮДЖИСИ, как №3–4, tools/factory video draft), проверить, что видна; 7) строка в CHANGELOG, commit только своих файлов. №1–4 не трогать. Без трат, установок, удалений, публикаций." >>$LOG 2>&1
  echo "$(date) конец №$n код $?" >>$LOG
done
