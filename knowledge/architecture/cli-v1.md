# Команды завода `factory`, v1 — 4.11.2026 (этап А5)

Зачем: единая дверь к конвейеру для Студии, Claude, другого агента и человека в терминале (аудит кода §3.1: «нет единой точки
входа»). Команды **оборачивают существующие скрипты**, не переписывая их (этап Г1); новое пишется только там, где скрипта нет.
Связано: [`../AUDIT-code-2026-11-04.md`](../AUDIT-code-2026-11-04.md), [`events-v1.md`](events-v1.md), [`elements-v1.md`](elements-v1.md).

**Взято из open source (проверить на шаге Г1):** **Typer** (Python, на основе Click) — подкоманды, справка и проверка аргументов
из коробки; **Huey + SqliteHuey** — очередь задач на том же SQLite, без отдельного сервера Redis, безопасна для нескольких
процессов на одной машине; при переезде на сервер тот же код переключается на Redis/Postgres
([Huey SQLite](https://huey.readthedocs.io/en/1.11.0/sqlite.html)).

## 1. Общие правила всех команд
- Запуск: `factory <группа> <команда> [аргументы] [--json] [--workspace own] [--dry-run]`.
- `--json` печатает отчёт: `{"command", "ok", "inputs", "outputs":[пути], "events":[id], "seconds", "warnings", "spend"}`.
- Коды выхода: `0` успех, `1` ошибка, `2` проверка не пройдена (Проверяющий/Критик), `3` нужен «да» на трату.
- Каждая команда пишет события (`job.started/finished/failed` + свои), пути берёт только из `paths.py`.
- Платные шаги (Fish, Magnific, Higgsfield) без подтверждённого `spend.approved` выходят с кодом `3` и ничего не тратят.
- `--dry-run` показывает, что будет сделано, без записи файлов и событий.
- Удаления в командах нет. Команды `base` только добавляют.

## 2. Команды
Статус: **обёртка** — над существующим скриптом; **новая** — пишется; **есть** — уже инструмент завода.

### База
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `base add <событие.json>` | записать событие с проверкой схемы | — | новая |
| `base rebuild` | пересобрать индекс SQLite/FTS5 из журнала | — | новая |
| `base embed` | посчитать векторы текста и картинок | USER-bge-m3 / SigLIP2 (после замера) | новая |
| `base search "<запрос>" [--image <кадр>]` | поиск по смыслу/картинке/тексту | индекс | новая |
| `base import <источник>` | перенос старого знания по карте | `import-map.md` | новая |
| `base rules [--pending]` / `base rule approve|reject <id>` | правила на утверждение | события `rule.*` | новая |
| `base stats [--style <s>]` | отчёт роста: правок на ролик по стилю | индекс | новая |

### Приём
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `fetch <ссылка> [--style s] [--project p] [--as ref|source] [--analyze] [--approve-spend]` | скачать и разложить по дверям, событие; `--analyze` — сразу разбор (4.11); Instagram через Apify только с `--approve-spend` | yt-dlp, Apify | ✅ 4.11 |
| `inbox sync <папка> --project p` | забрать клипы из iCloud «входящие» и расшифровать | `sync_transcribe.sh` | обёртка |
| `footage <папка> [--project p]` | разбор исходников | `tools/footage.py` | есть (+события) |
| `album <ссылка>` | общий альбом iCloud | `icloud_shared_album.py` | обёртка |

### Разбор
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `analyze transcribe <видео|папка голосовых>` | слова с таймингами; голосовые из экспорта чата | `gigaam_transcribe.py`, `vad_segments.py`, `transcribe_voices.py` | обёртка |
| `analyze moodboard <видео> [--style s]` | мудборд, планы, палитра, ритм | `tools/moodboard.py` | есть (+события, +картинки базы) |
| `analyze camera <видео>` | движение камеры по планам | `camera_motion.py` | обёртка |
| `analyze faces <видео>` | где лицо по кадрам | `detect_faces.py`, `tools/faces_xy.py` | обёртка |
| `analyze plane <видео>` | трекинг плоскости (стена/пол) для «слова в сцене» | `track_plane.py` | обёртка |
| `analyze read <ref-id> [--force]` | **читалка**: подписи, текст в кадре, лица, удары звука по времени → `reading.json` + `analysis.done` kind `reading` с цифрами стиля ([reader-v0.1](reader-v0.1.md)); шаг очереди `read-ref` | `engine/factory/reading.py`, `vision.js` (Apple Vision через `osascript`) | ✅ 4.11 |
| `analyze ref <ref-id> [--lang ru] [--force]` | всё сразу для рефа (с 4.11 вместе с читалкой); результаты в `<папка видео>/analysis/<имя видео>/`; `--force` — новые события исправляют прежние (4.11) | все выше | ✅ 4.11 |

### Нарезка
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `cut talk <клипы> --mode nata|vlad|kurchanov|basic` | вырезать паузы, паразиты, повторы | `make_cuts.py`, `make_nata_cut.py`, `prep_clip.py`, `prep_reel.py`, `make_vlad_cut.py`, `kurchanov_cuts.py` | обёртка |
| `cut tighten <ролик>` | дорезать паузы | `tighten_pauses.py` | обёртка |
| `cut smooth <ролик>` | мягкие звуковые стыки | `rebuild_cut_smooth.py` | обёртка |
| `cut crop <видео>` | 16:9 → 9:16 за лицом | `make_vertical_crop.py` | обёртка |

### План и сцена
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `plan build <ролик>` | замысел ролика (слова, вставки по смыслу) | `plans/<ролик>.py`, `plan_tools.py`, `plans/mono_lib.py`, `plans/free_lib.py`, `plan_inserts2.py` | обёртка |
| `scene expand <ролик>` | развёрнутый план `scene.json` по стилю vN | функция развёртывания стиля | новая (этап Е1) |
| `scene apply <ролик>` | наложить правки `overrides.json` | — | новая |
| `score <ролик>` | партитура | `tools/score.py` | есть |

### Ассеты
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `assets stock "<запрос>"` | стоки Mixkit/Pixabay | `stock_pick.py`, `pixabay_search.py`, `pixabay_videos.py`, `stock_sheet.sh` | обёртка (убрать `/tmp`) |
| `assets meme "<запрос>"` / `assets sfx "<запрос>"` | мемы и звуки | `meme_fetch.py`, `meme_prep.py`, `meme_sfx.py` | обёртка |
| `assets library build` | раскладка библиотеки вставок | `build_library.py`, `build_library_photos.py`, `library_seed.py` | обёртка (убрать `/tmp`) |
| `assets cutout|matte <файл>` | вырезка фона, маска человека | `cutout.py`, `make_matte.py` | обёртка |
| `assets look <видео>` | цвет и кожа | `nata_beauty.py` | обёртка |
| `assets textcolor <видео>` | цвет слов по фону | `pick_text_colors.py` | обёртка |
| `assets screen <папка>` | запись экрана Finder | `tools/finder_record.py` | обёртка |

### Голоса
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `voice say <текст|script.json> --voice v` | озвучка (Fish — с тратой) | `make_dialog_fish.py`, `make_vibe_voice.py`, `blender/dialog/make_voices.py`, `make_dialog_edge.py` (Edge TTS, проба) | обёртка |
| `voice align <ролик>` | подписи по реальной речи | `align_captions.py` | обёртка |
| `voice merge <a> <b>` | склейка дорожек | `merge_dialogs.py` | обёртка |
| `voice stress add <слово> <уда+рение>` | словарь ударений | — | новая |

### Рендер и выдача
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `render draft <композиция>` | черновик 540×960 | `render_draft.sh` | обёртка |
| `render final <композиция>` | полный + −14 LUFS | `render_reel.sh` | обёртка |
| `render deliver <композиция>` | в iCloud «готовые» + 720p для телефона | `render_deliver.sh` | обёртка |
| `render cards` | карточки ProRes с альфой | `render_cards.mjs` | обёртка |
| `render blender <сцена>` / `render hf <проект>` | Blender, HyperFrames | `blender/*/`, `hyperframes render` | обёртка |

### Качество
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `check video <ролик>` | **Проверяющий**: все автопроверки + правила из базы | `check_pauses.mjs`, `check_inserts.mjs`, `tools/flashscan.py` + новые `loudness`, `check_box_min`, `safe_zone`, `text_not_on_face`, `unique_inserts` | обёртка + новые |
| `critic <ролик>` | **Критик**: 30 кадров + партитура + правила + отказы → замечания | Claude / локальная VLM | новая |
| `vary <ролик> --n 3 --axes …` | варианты монтажа | планы с другими параметрами | новая |
| `similarity <a> <b> …` | матрица сходства | vPDQ + Chromaprint | новая (установка по «да») |
| `meta clean <файл>` | очистка метаданных | ffmpeg `-map_metadata -1` | новая |

### Дом и очередь
| Команда | Что | Внутри | Статус |
|---|---|---|---|
| `house check` | проверка дома | `tools/check.py` | есть |
| `house audit` | опись скриптов (как аудит 4.11) | скрипт описи из сессии 4.11 | новая (перенести) |
| `jobs add|list|result|worker` | очередь задач; обработчик стартует вместе со `studio`, второй не запускается (замок `.cache/worker.lock`); шаги очереди `fetch`, `analyze-ref`, `footage` вызывают сами команды завода (4.11) | Huey + SqliteHuey | ✅ 4.11 (`cancel|retry` — позже) |
| `rules load [файл]` · `rules for --video … [--style …] [--format …]` | правила слоями в Базу; один список правил на ролик | `engine/factory/rules.py`, `knowledge/rules/layers.json` | ✅ 11.11 |
| `studio [--port]` | Студия http://127.0.0.1:8765 + обработчик очереди | FastAPI + `engine/studio/dist` | ✅ 4.11 |
| `spend approve <job>` | «да» на трату | событие `spend.approved` | новая |

## 3. Покрытие
Все 53 скрипта ядра конвейера из аудита (§2.1–2.2) попали в команды (проверено скриптом по тексту аудита 4.11); `paths.py`/`paths.sh`
— не команда, а общий модуль путей, им пользуются все команды. Разовые скрипты роликов (§2.3: Курчанов, партия 28,
крипто и др.) в CLI не идут — они переезжают в `scripts/projects/<проект>/` (Г3) и запускаются только для пересборки.
Забытые пробы (`make_dialog.py`, `make_dialog3.py`, `mixamo_test.py` и др.) — в список на архив (по «да»).
