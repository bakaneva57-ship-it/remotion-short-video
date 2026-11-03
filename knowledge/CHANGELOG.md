# CHANGELOG завода — паспорт изменений системы

Сюда пишется каждое изменение **кода, структуры, правил, инструментов** (по роликам — в их PASSPORT.md, по проектам — в CHANGELOG проекта).
Новые записи сверху. Запись делается сразу после изменения, не в конце сессии.

Формат записи:
```
## ГГГГ-ММ-ДД — <коротко что>
- **Было:** …
- **Стало:** …
- **Почему:** … (слова пользователя дословно, если это её решение)
- **Затронуто:** файлы / проекты / ролики
- **Проверено:** чем (tsc, кадр, check.py, рендер)
- **Откат:** коммит до изменения
```

## 2026-11-03 (вечер, 5) — новая дверь `games/`, игра «Другими глазами»
- **Было:** игр в доме не было.
- **Стало:** `games/README.md` (реестр игр), `games/drugimi-glazami/` (README-паспорт с решениями, IDEA дословно, CONCEPT на страницу,
  CHANGELOG, `media/` вне git); строки в `CLAUDE.md`, `README.md`, `knowledge/README.md`; `.gitignore` → `games/*/media/`.
- **Почему:** «Давай сделаем 2D-новеллу… Где держать? Хорошо, давай создавай папку».
- **Затронуто:** `games/`, `CLAUDE.md`, `README.md`, `.gitignore`, `knowledge/README.md`, `knowledge/ROADMAP.md`.
- **Проверено:** `tools/check.py`.
- **Откат:** коммит `c5eedf0`.

## 2026-11-03 (вечер, 4) — озвучка Vibe: ключ Fish можно передать переменной окружения
- **Было:** `make_vibe_voice.py` брал `FISH_AUDIO_API_KEY` только из `engine/remotion/.env`.
- **Стало:** сначала переменная окружения `FISH_AUDIO_API_KEY` (ключ, данный в чате, не сохраняется в файл), иначе `.env`.
  Рядом появились разметки Whisper `engine/remotion/data/whisper/vo01.json`, `vo03.json`, `vo04a.json`.
- **Почему:** правка из параллельного чата про озвучку Vibe; запись добавлена чатом «игра-новелла», чтобы паспорт не отставал
  (тот чат может дописать подробности).
- **Затронуто:** `engine/remotion/scripts/make_vibe_voice.py`, `engine/remotion/data/whisper/`.
- **Проверено:** только просмотр diff (3 строки, логика чтения `.env` не изменена). Дополнение (чат what-if): правка моя, для озвучки «Claude — президент» ключом из чата;
  `data/whisper/vo*.json` — резервные копии GigaAM при повторных попытках (так пишет `gigaam_transcribe.py`); 6 фраз сгенерированы, tsc 0, рендер v3 проверен.
- **Откат:** `git checkout engine/remotion/scripts/make_vibe_voice.py` (коммит `c5eedf0`).

## 2026-11-03 (вечер, 3) — Higgsfield Video Engineer поставлен на пробу
- **Было:** фильмов «кодом с трассировкой лучей» не было.
- **Стало:** `engine/video-engineer/` (клон `higgsfield-ai/higgsfield-video-engineer`, MIT, вне git), навык `code-based-films`
  ссылкой в `~/.claude/skills/`, строка в таблице дверей `CLAUDE.md`. Скорость на M1 записана в исследовании.
- **Почему:** «Давай отдельно разберем… Hixfeld Video Engineer. Давай его поставим, если нужно. Проверим.»
- **Затронуто:** `.gitignore`, `CLAUDE.md`, `knowledge/research/2026-11-03-higgsfield-skills-and-ai-video-cost.md`.
- **Проверено:** `hve setup` ок, `hve hello` (10 с), кадр 300 примера в черновике (43 с), картинки просмотрены.
- **Откат:** удалить `engine/video-engineer/` и ссылку `~/.claude/skills/code-based-films` (после «да»).

## 2026-11-03 (вечер, 2) — проект «А что если…», сторож Higgsfield
- **Было:** AI-видео без лица не делали; за Higgsfield никто не следил.
- **Стало:** проект `projects/what-if/` (README, CHANGELOG, паспорт ролика `claude-president`); композиция
  `WhatIf-claude-president` (`engine/remotion/src/whatif/WhatIfClaude.tsx`): 2 блока Seedance 2.0 Mini из Magnific + счётчик,
  шкала, курсивные подписи в стиле «Heatwave Park». Инструмент `tools/watch_higgsfield.py` (changelog, репозитории, коммиты, версия CLI;
  состояние `knowledge/research/higgsfield-watch.json`, отчёт `higgsfield-watch.md`), шаг в протоколе начала сессии раз в 7 дней.
- **Почему:** «да запускай» (Magnific, Seedance 2.0 Mini, 720p); «Я хочу, чтобы ты следил за Higgsfield, за обновлениями».
- **Затронуто:** `CLAUDE.md`, `engine/remotion/src/Root.tsx`, `src/whatif/`, `tools/`, `projects/what-if/`, `projects/README.md`,
  `knowledge/pitfalls.md`, `knowledge/research/`.
- **Проверено:** `npx tsc --noEmit` 0 ошибок; черновик 20,0 с, кадры просмотрены; сторож отработал дважды (снимок + «без изменений»);
  потрачено 2 800 кр. Magnific (остаток ~328 тыс.).
- **Откат:** коммит `a145a6e`.

## 2026-11-03 (вечер) — Higgsfield: CLI и навыки установлены
- **Было:** Higgsfield не был подключён; коннектор claude.ai требует авторизации (окно без входа OAuth).
- **Стало:** `higgsfield` 1.2.2 в `/usr/local/bin` (ставила пользователь через sudo), вход выполнен (аккаунт dariawork042@gmail.com,
  workspace Private `fa591554-…`, тариф free, **0 кредитов**). 9 навыков `higgsfield-*` из официального `higgsfield-ai/skills`
  лежат в `~/.agents/skills`, в `~/.claude/skills` на них ссылки (так их обновит `npx skills update`). Заодно поставился `find-skills`.
- **Почему:** пользователь попросила: «Set up Higgsfield for me so I can generate images and videos from here».
- **Затронуто:** только системные папки вне дома (`~/.claude/skills`, `~/.agents/skills`, глобальный npm); в доме `knowledge/pitfalls.md`.
- **Проверено:** `higgsfield version`, `higgsfield account status`, 9 ссылок в `~/.claude/skills`. Тестовую генерацию не делали: нет кредитов, нужно «да».
- **Откат:** `npm rm -g @higgsfield/cli`; `npx skills remove -g --skill 'higgsfield-*'` и удалить ссылки `~/.claude/skills/higgsfield-*` (после «да»).

## 2026-11-03 (день, 2-й чат) — инструмент разбора исходников `tools/footage.py`
- **Было:** разбор папки клипов (дата, дубли « 2», группировка, контактные листы) делался вручную командами в чате; `cmp` дублей
  зависал на облачных файлах; готового инструмента не было (только `stock_sheet.sh` для стоков и `moodboard.py` для рефа).
- **Стало:** `tools/footage.py <папка | входящие/<имя>> projects/<п>/footage/` → `footage.json`, `FOOTAGE.md` (выходы по паузам
  в съёмке, таблица клипов, дубли SAME/DIFF), `sheet-NN.jpg` по выходу, `frames/` (полоски по 5 кадров, вне git).
  Облачные файлы пропускает (флаг dataless или `st_blocks` < половины размера), время показывает в поясе съёмки iPhone.
  Путь к обмену iCloud берёт из `paths.py`. Ничего не удаляет.
- **Почему:** первый шаг Пусана по `projects/busan/PLAN.md` (метаданные, контактные листы, карта мест); пригодится всем проектам.
- **Затронуто:** `tools/footage.py`, `CLAUDE.md` (список инструментов), `.gitignore` (`projects/**/footage/frames/`),
  `knowledge/pitfalls.md`, `projects/busan/`.
- **Проверено:** прогон на `входящие/Пусан`: 14 скачанных клипов за 8 с, 136 облачных пропущены без зависания, листы просмотрены.
- **Откат:** коммит `fa2fc0d`.

## 2026-11-03 (поздно) — из `Desktop/монтаж` берём только нужное
- **Было:** план перенести все 26 папок (~7,6 ГБ из облака + 14,5 ГБ не влезало); iCloud отдавал файлы с 0%.
- **Стало:** переносятся 7 папок (~2 ГБ): шрифты (`fonts`, `шрифты`), фото (`моя внешность` → `library/persona`), рефы
  (`ЛУЧШИЙ МОНТАЖ`, `примеры`, `пример ультра монтаж` → `library/refs/`), `озвучка лифт`. Остальное — архив в iCloud
  `~/Desktop/монтаж`; ссылки в 13 документах возвращены на архив; README `first-tests`, `mult-reels`, `library`, `projects` поправлены.
- **Почему:** «Нужны ли нам те файлы для дальнейшей работы?… выделим самое важное… не будем забирать исходники, которые
  нам не нужны» (пользователь, 3.11). Проверено: рабочие копии клипов уже в `engine/remotion/inbox/` (past, slezy, b1–b3,
  v2–v4, nata, yes, competitors, cartoons, vlad), шрифты из `fonts/` в движке частично (4 из ~10).
- **Затронуто:** `tools/move-plan-2026-11-03.json`, `CLAUDE.md`, `paths.py`, `knowledge/ROADMAP.md`, `library/README.md`, проекты.
- **Проверено:** `check.py`, процесс переноса перезапущен (`pgrep`).

## 2026-11-03 (вечер) — медиа в дом, HyperFrames, журнал, GitHub
- **Было:** исходники и рефы в `~/Desktop/монтаж` (iCloud, ~22 ГБ, почти всё только в облаке); HyperFrames не установлен;
  журнал видео и сайтов общий в `~/Desktop/Сайты/Журнал`; GitHub-копия не обновлялась с 22.10; память чата в папке `Desktop/монтаж`.
- **Стало:** новые двери `library/` (общие рефы, прошлый опыт, фото, шрифты), `projects/<п>/media/` (исходники проекта),
  `archive/`, `journal/` (план разделения), ярлык `renders`; `paths.py` + LIBRARY, ARCHIVE. Перенос 26 папок идёт в фоне
  (`tools/move_from_icloud.py`, план `tools/move-plan-2026-11-03.json`, журнал `archive/move-from-icloud.log`).
  Проекты `first-tests`, `mult-reels`. HyperFrames 0.9.7 в `engine/hyperframes` (+4 навыка, телеметрия выключена).
  Память скопирована в папку чата `~/content-factory`. `content-factory.code-workspace`. Все коммиты отправлены на GitHub.
- **Почему:** «папка монтаж тоже должна быть там… сегментированно переместить… Хайперфреймс — да… Журнал надо разделять»
  (пользователь, 3.11).
- **Затронуто:** `.gitignore`, `CLAUDE.md`, `paths.py|sh`, `b1_assets.py`, `b23_assets.py`, `projects/README.md`, 28 документов
  (ссылки на медиа), память, `knowledge/ROADMAP.md`, `knowledge/sessions/2026-11-03-реорганизация-дома.md`.
- **Проверено:** `check.py` 0 нарушений, `tsc` 0, рендер HyperFrames `starter` (1080×1920), первая папка перенесена (`фейк ии`).
- **Откат:** коммит `448c2ac`.

## 2026-11-03 — реорганизация «один дом — много дверей»
- **Было:** код и документы в `~/remotion-short-video` (`docs/` вперемешку: правила, проекты, исследования, хроника);
  видео-наработки и тексты частично в `~/Desktop/Сайты` (в iCloud); 216 файлов вне git с 29.10; пути пользователя
  прописаны в 10 скриптах; `tsc` 77 ошибок; нет паспортов роликов и партитур; роадмап не обновлялся с 30.10.
- **Стало:** дом `~/content-factory` (git): `engine/remotion` (код), `engine/blender`, `engine/hyperframes` (ждёт установки),
  `knowledge/` (по видам информации), `projects/` (13 проектов, у каждого README + CHANGELOG; 20 роликов `dadaria-reels`
  с PASSPORT + SCORE), `tools/` (check, score, moodboard). Пути только в `engine/remotion/scripts/paths.py|paths.sh`.
  `~/remotion-short-video` и `~/Desktop/монтаж/проект-remotion` — ярлыки. Видео-медиа из «Сайтов» перенесены в `~/Desktop/монтаж`.
- **Почему:** «Нам нужно иметь "один дом" и "много дверей"… Архитектура превыше всего! Качество кода превыше всего!… Каждое
  наше изменение, корректировка, ошибка должны иметь паспорт изменений» (пользователь, 3.11).
- **Затронуто:** вся структура; скрипты `render_deliver.sh`, `render_reel.sh`, `render_draft.sh`, `sync_transcribe.sh`,
  `render_cards.mjs`, `build_kurchanov*.py`, `b1_assets.py`, `b23_assets.py`, `blender/dialog/make_voices.py`;
  `src/yt` (точки входа через `roots.tsx`, удалены неиспользуемые `Button`, `Arrow`), `tsconfig` lib ES2020; ссылки в 83 документах и памяти.
- **Проверено:** `npx tsc --noEmit` 0 ошибок; кадры `Tretya-3` и `Free-H1` рендерятся из нового места; `tools/check.py` 0 нарушений;
  `score.py` на 20 планах; `moodboard.py` на двух роликах (точность событий 76%/72% против плана «Делегируй»).
- **Откат:** коммит `a71ac59` (снимок до переезда).
- **Подробно:** [`AUDIT-2026-11-03.md`](AUDIT-2026-11-03.md).

## До 2026-11-03
История изменений до появления этого файла: `knowledge/sessions/` (сводки сессий), `knowledge/history/structure-log-2026-10-23.md`
(переносы 23.10), `git log` (коммиты с 20.10).
