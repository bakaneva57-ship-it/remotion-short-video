# Карта переноса старого знания в Базу — 4.11.2026 (этап А4)

Решение 4.11: знание переносится событиями-импортом (`actor: import:<документ>`), **документы остаются на месте**.
Схема событий: [`events-v1.md`](events-v1.md). Выполняется на шаге Б3 (после «делаем» на этап Б).

## 1. Источники → события
Количество посчитано 4.11 по файлам дома (≈ — точное число даст разбор).

| # | Источник | Сколько | События | Как разбирать |
|---|---|---|---|---|
| 1 | `knowledge/styles/README.md` (таблица + карточки) | 16 стилей | `style.created` ×16, `reference.added` (где указан реф), `style.pattern_linked`, `reaction.recorded` (поле «Реакция») | таблица — скриптом; карточки — скрипт + просмотр Claude |
| 2 | `knowledge/styles/nata.md`, `projects/kurchanov/PLAYBOOK.md` | 2 | `style.versioned` (параметры: цвета, размеры, ритм), `pattern.defined`, `rule.proposed`→`approved` (правила стиля) | Claude по документу, список на утверждение |
| 3 | `knowledge/patterns/catalog.md` | 38 карточек | `pattern.defined` ×38 (статус проверен/проба/не проверен/отклонён), `reaction.recorded` (цитаты), `pattern.observed` (где применён) | скрипт по заголовкам `###` + поля карточки |
| 4 | `knowledge/patterns/associations.md`, `insert-selection.md`, `cartoon-rules.md` | 3 | `pattern.defined`, `rule.approved` | Claude, список на утверждение |
| 5 | `knowledge/rules/README.md` (общий свод) | ≈60 пунктов | `rule.approved` (scope: завод/формат) + `check` | скрипт + разметка `check` вручную (§2) |
| 6 | `knowledge/rules/checklist.md` | ≈60 пунктов | `rule.approved` + `check.kind=auto` там, где есть скрипт (§2), иначе `critic` | скрипт + сопоставление со скриптами |
| 7 | `knowledge/formats/**` (плейбуки форматов) | 8 файлов | `rule.approved` (scope `engine:*`), `decision.recorded` | Claude |
| 8 | `knowledge/pitfalls.md` | 97 строк таблиц (≈95 ошибок) | `error.found` ×≈95 | скрипт по строкам таблиц |
| 9 | `projects/*/README.md` | 16 | `project.created` (стиль, если указан) | скрипт по таблице паспорта |
| 10 | `projects/*/CHANGELOG.md` | 16 | `decision.recorded` (поле «Почему», цитаты) | скрипт |
| 11 | `projects/**/videos/*/PASSPORT.md` | 18 | `video.created`, `video.version_rendered` (таблица версий), `feedback.said` (таблица правок, **дословно**), `error.found` (таблица ошибок), `reaction.recorded` | скрипт по таблицам |
| 12 | `projects/**/videos/*/SCORE.md` | 18 | `analysis.done` (`kind=score`, путь) | скрипт |
| 13 | `projects/*/moodboard/*/moodboard.json` + кадры | 1 (car-ref) | `reference.added`, `analysis.done` (moodboard), `shot.detected` по планам + картинки в `base/images/keyframes/` | скрипт |
| 14 | `projects/busan/footage/footage.json` | 1 | `footage.analyzed` | скрипт |
| 15 | `library/refs/**` видео | 44 файла | `reference.added` ×44 (площадка/автор из имени папки, иначе `unknown`); разбор — позже, шаг В2 | скрипт |
| 16 | Память Claude `~/.claude/projects/-Users-darabakaneva-content-factory/memory/*.md` | 44 | `feedback.said`/`decision.recorded` (цитаты пользователя); если то же уже есть в документах — только `refs` на существующее событие | Claude, сверка дублей |
| 17 | `knowledge/CHANGELOG.md` | 15 записей (на 4.11, растёт) | `decision.recorded` (цитаты из «Почему») | скрипт |
| 18 | `knowledge/research/*` | 23 | `research.recorded` ×23 | скрипт |
| 19 | `knowledge/credits.md` | 1 | `asset.added` для источников (лицензии) | скрипт |
| 20 | `engine/remotion/src/nata/*-plan.json` и др. планы | ≈15 | не события: путь плана в `video.version_rendered.plan_path`; станут `scene.json` на этапе Е | — |

**Не переносятся:** `knowledge/sessions/*` (хроника, цитаты оттуда уже в паспортах и памяти), `knowledge/history/*`
(старые карты), `rules/rules-of-work.md` и `rules/manager-role.md` (правила процесса — остаются в документах и `CLAUDE.md`),
`games/` (своя дверь, база видео их не касается).

## 2. Правила с автоматической проверкой (что уже можно проверять скриптами)
| Правило (из чек-листа/свода) | Проверка (`check.kind=auto`) | Скрипт сейчас |
|---|---|---|
| Пауз в речи нет | `check_pauses` | `scripts/check_pauses.mjs` |
| Без вставки не дольше 3 с; вставка ≥3 с | `check_inserts` | `scripts/check_inserts.mjs` |
| Нет мигания между вставками | `flashscan` | `scripts/tools/flashscan.py` |
| Громкость −14 LUFS | `loudness` | `render_reel.sh` (ffmpeg loudnorm) — нужна отдельная проверка |
| Текст не на лице | `text_not_on_face` | `detect_faces.py` / `faces_xy.py` + элементы — **новая проверка** (нужен `scene.json`) |
| Окно ≥400 px, рядом с человеком | `check_box_min` | **новая** (по `scene.json`) |
| Текст в безопасной зоне площадки | `safe_zone` | **новая** (накладки площадок, Е4) |
| Каждая вставка один раз за ролик | `unique_inserts` | **новая** (по `scene.json`) |
Остальные пункты (смысл вставки, юмор, «шаблонность») — `check.kind=critic`.

## 3. Правила импорта
1. **Повторный запуск не дублирует:** id события импорта = `ev-<дата документа>-000000-<4 знака хэша (источник + строка)>`;
   уже записанное пропускается.
2. Время события = дата из документа (строка таблицы, заголовок записи); нет даты — дата последнего коммита файла.
3. Цитаты пользователя — дословно; где источник пересказывает своими словами, `kind` не `quote`, а пометка `paraphrase: true`.
4. Разбор таблиц — скриптом; разбор прозы (карточки стилей, плейбуки) — Claude готовит события, **пользователь видит сводку**
   («найдено 16 стилей, 38 паттернов, 120 правил…») перед записью.
5. После импорта — отчёт: сколько событий каждого типа из каждого источника (проверка шага Б3: совпадает с §1).
