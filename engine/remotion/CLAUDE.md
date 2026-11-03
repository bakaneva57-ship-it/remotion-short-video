# Движок Remotion (engine/remotion)

Код роликов. Все команды запускать **из этой папки** (`cd ~/content-factory/engine/remotion`).
Старый адрес `~/remotion-short-video` теперь ярлык сюда (для старых записей и памяти).

## Устройство

| Папка | Что | Зависит от |
|---|---|---|
| `src/Root.tsx` | реестр композиций (id → компонент) | всё в `src/` |
| `src/nata/kit.tsx` | общий набор «как Ната»: окна, вставки, плашки, HookTitle, тема | — |
| `src/nata/*.tsx` | ролики на наборе (T1–T4, Mono3–5, Yes, B1–B3) | `kit.tsx` + план JSON |
| `src/free/FreeReel.tsx` | свободный движок экспериментов (камера, цвет, вставки, подписи) | план `src/free/*-plan.json` |
| `src/<проект>/` | композиции старых проектов (lyova, ultra, crypto, yt, lift, vibe…) | — |
| `scripts/paths.py`, `paths.sh` | **единственное место путей** вне движка | — |
| `scripts/plan_tools.py` | раскладка вставок, проверка чек-листа при записи плана | — |
| `scripts/plans/*.py` | планы роликов → JSON для `src/` | `plan_tools.py`, `mono_lib.py`, `free_lib.py` |
| `scripts/*` | конвейер: расшифровка, нарезка, красота, лица, сток, рендер | `paths.*` |
| `data/` | словари, расшифровки, каталоги вставок | — |
| `public/` | ассеты и медиа для рендера (тяжёлое вне git) | — |
| `inbox/`, `work/` | копии исходников и рабочие файлы (вне git) | — |

Направление зависимостей: `scripts/plans` → JSON → `src/`; `src/` не знает о `scripts/`; ничего в движке не знает о
`projects/` (кроме чтения данных проекта через `paths.PROJECTS`).

## Конвейер разговорного ролика

`sync_transcribe.sh <папка iCloud> <код>` → `prep_reel.py` (нарезка, красота, паузы, лица) → `scripts/plans/<код>.py`
(план, проверка чек-листа) → `render_draft.sh <Композиция>` → проверка кадров → `render_deliver.sh <Композиция> <имя>`
(−14 LUFS, iCloud `готовые` + 720p `для-телефона`). Партитура ролика: `python3 ../../tools/score.py <план.json>`.

## Команды

- Предпросмотр: `node node_modules/@remotion/cli/remotion-cli.js studio --no-open --port=3000`.
- Черновик: `zsh scripts/render_draft.sh <Композиция> [имя]` → `~/Movies/Ролики/ЧЕРНОВИКИ/`.
- Полный рендер в соцсети: `zsh scripts/render_deliver.sh <Композиция> <имя> [concurrency] [порт]`.
- Кадр для проверки: `npx remotion still <Композиция> <файл.png> --frame=N --scale=0.4 --port=3191`.
- Субтитры (GigaAM): `.venv/bin/python scripts/gigaam_transcribe.py <видео> <json>`; словарь `data/glossary.json`.
- Пересборка медиа «Слёзы» после чистки диска: `zsh scripts/rebuild_media.sh`.
- Проверка типов: `npx tsc --noEmit` (должно быть 0 ошибок).

## Факты

- Видео для Remotion только H.264 `.mp4`, не HEVC `.MOV`. Речь русская (GigaAM; Whisper `medium` запасной).
- 8 ГБ RAM: два рендера одновременно только с `--concurrency=1` у второго и разными портами.
- zsh не делит строку на слова: массивы или `bash -c`. На macOS `sed -i ''`.
- Ловушки подробно: `knowledge/pitfalls.md`.
