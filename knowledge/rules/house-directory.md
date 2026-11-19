# Подробная карта дома

При работе с движками, инструментами, медиатекой и внешними путями.

## Двери дома

| Дверь | Что там | Кто читает |
|---|---|---|
| `knowledge/` | **внутренние документы**: правила, форматы, стили, приёмы, ошибки, роадмап, паспорт изменений, хроника, исследования, шаблоны. Оглавление: [`knowledge/README.md`](../../knowledge/README.md) | Claude перед любой работой |
| `projects/` | **видео-проекты**: у каждого README (паспорт проекта), CHANGELOG, `videos/<ролик>/` с PASSPORT.md и SCORE.md, `media/` (исходники, нужные для новой работы, вне git), `moodboard/`. Реестр: [`projects/README.md`](../../projects/README.md) | работа над конкретным роликом |
| `games/` | **игры**: веб-новеллы в браузере, у каждой паспорт README, CHANGELOG, IDEA (идея дословно), CONCEPT, `media/` (вне git). Реестр: [`games/README.md`](../../games/README.md) | работа над игрой |
| `base/` | **База завода** (отдельный приватный репозиторий `content-factory-base`): журнал событий `events/*.jsonl` (только добавление), картинки, схема. Писать только `tools/factory base add`. Опись: `base/README.md` | перед новым роликом: правила, паттерны, правки |
| `library/` | **общая медиатека** (вне git): рефы `refs/`, прошлый опыт монтажёров, фото пользователя `persona/`, шрифты. Опись: [`library/README.md`](../../library/README.md) | подбор рефов, стили, вставки |
| `journal/` | **бортовой журнал видео**: дни, шаги, позывные видео-проектов (отделён от журнала сайтов 3.11) | начало и конец дня |
| `archive/` | старые копии и прототипы (вне git), только для справки | редко |
| `renders` | ярлык на `~/Movies/Ролики` — все готовые рендеры и черновики | выдача |
| `engine/remotion/` | **код** Remotion: `src/` композиции, `scripts/` конвейер, `public/` ассеты. Команды: [`engine/remotion/CLAUDE.md`](../../engine/remotion/CLAUDE.md) | правки кода, рендер |
| `engine/blender/` | 3D: скрипты Blender (диалог, лифт, вайб) | формат D |
| `engine/hyperframes/` | HyperFrames (HTML → MP4) | моушен-графика HTML |
| `engine/studio/` | **Студия** (интерфейс, React + Vite, вид «Лайтбокс»): `npm run build`, запуск `tools/factory studio` → http://127.0.0.1:8765 | работа с заводом мышкой |
| `engine/factory/` | **команды завода `factory`** (Python, Click): База, позже весь конвейер. Запуск `tools/factory <группа> <команда>`. Список: `knowledge/architecture/cli-v1.md` | всегда |
| `engine/video-engineer/` | Higgsfield Video Engineer (вне git, `git pull`): фильмы кодом, свой WebGPU-трассировщик; навык `code-based-films` | код-мульты (проба) |
| `engine/capcut/` | проба CapCut (14.11): окружение `.venv` с pyCapCut (вне git); `tools/capcut_draft.py <ролик>` — план ролика → черновик CapCut в `~/Movies/Ролики/ЧЕРНОВИКИ/capcut/` | доводка руками в CapCut (проба) |
| `tools/` | инструменты завода: `check.py` (проверка дома), `moodboard.py` (мудборд рефа), `score.py` (партитура ролика), `stop_check.py` (хук конца ответа), `move_from_icloud.py` (перенос из iCloud без зависаний), `footage.py` (разбор исходников: метаданные, дубли, выходы, контактные листы), `watch_higgsfield.py` (сторож обновлений Higgsfield), `studio_shot.mjs` (снимки страниц Студии для самопроверки), `usage_report.py` (недельный отчёт: расход Claude по моделям, чатам, агентам + прогресс по Базе → `knowledge/usage/`), `cutout.swift` (вырезка человека из фона встроенным зрением Mac → PNG/AVIF с прозрачностью) | всегда |
| `.claude/` | навыки Remotion, агенты-сценаристы, `settings.json` (Stop-хук: не даёт закончить, если код/план изменён без записи в CHANGELOG/PASSPORT) | Claude Code |

Вне дома: рендеры `~/Movies/Ролики` (ярлык `renders`), обмен с телефоном iCloud `Монтаж-обмен/входящие|готовые|для-телефона`,
**архив исходников** `~/Desktop/монтаж` (iCloud: законченные проекты, рабочие копии их клипов — в `engine/remotion/inbox/`). Все пути задаются только в
`engine/remotion/scripts/paths.py` (`paths.sh` для shell); в коде больше нигде.
**Чат открывать в папке `~/content-factory`** (VS Code: `content-factory.code-workspace`): тогда читаются этот файл, Stop-хук и память дома.
