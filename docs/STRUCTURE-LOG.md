# Журнал структуры проекта: что куда перенесено (23.10.2026)

Причина: два проекта (Reels про церковь и детский мультик «Макс») на одном Remotion-движке. Решение пользователя 23.10.2026: разделить по папкам, всё записать, чтобы можно было спросить «что куда перенёс».

## Перенесено (старый путь -> новый путь)
| Было | Стало |
|---|---|
| `docs/director/montage-rules.md` | `docs/projects/reels-church/montage-rules.md` |
| `docs/director/subtitle-rules.md` | `docs/projects/reels-church/subtitle-rules.md` |
| `docs/director/insert-rules.md` | `docs/projects/reels-church/insert-rules.md` |
| `docs/director/library.md` | `docs/projects/reels-church/library.md` |
| `docs/director/show-rules.md` | `docs/projects/reels-church/show-rules.md` |
| `docs/director/taste.md` | `docs/projects/reels-church/taste.md` |
| `docs/director/cartoon-rules.md` | `docs/shared/cartoon-rules.md` (общее, обе ветки) |
| `docs/cartoon/lyova-script.md` | `docs/projects/kids-max/script-v1.md` (архив; действующий `script-v2.md`) |
| `~/Movies/Ролики/milena-church-memes*.mp4` | `~/Movies/Ролики/reels-church/` (первая версия переименована `milena-church-memes.mp4` -> `milena-church-memes-v1.mp4`) |
| `~/Movies/Ролики/лёва-минута.mp4`, `лёва-пилот.mp4` | `~/Movies/Ролики/kids-max/` |
Пустые папки `docs/director/` и `docs/cartoon/` удалены (в них ничего не осталось).

## Ссылки обновлены
`CLAUDE.md`, `docs/research/*`, `docs/summaries/*`, `docs/projects/*`, `scripts/detect_faces.py`, `src/lyova/plan-minute.ts` и файлы памяти Claude (старые пути `docs/director/...` заменены новыми).

## Добавлено (новое)
- `docs/README.md` (карта), `docs/shared/README.md`, `docs/projects/reels-church/README.md`, `docs/projects/kids-max/README.md`.
- `docs/projects/kids-max/`: `kids-rules.md`, `three-cats-analysis.md`, `script-v2.md`.
- `.claude/agents/kids-script-writer.md` (агент-сценарист).
- В Remotion Studio композиции разложены по папкам `Reels-Church` и `Kids-Max`.

## Не двигалось (осознанно)
- Код в `src/`: уже разведён по папкам (`src/reel80/` для Reels, `src/lyova/` для мультика).
- Исходники и файлы пользователя на Рабочем столе (`МИЛЕНА ЦЕРКОВЬ ролики`, `лева мультик`, `мульты клод` и др.).
- `docs/research/`, `docs/summaries/`, `docs/pitfalls.md`, `docs/roadmap.md`, `docs/rules-of-work.md`, `docs/credits.md`: общие.
- Остальные готовые файлы в `~/Movies/Ролики/` (пробы, мульт-гайд и другие).

## Добавлено позже (23.10.2026, вечер)
- `src/lyova/plan-garage.ts`, `plan-part2.ts`, `LyovaGarage.tsx`, `LyovaFull.tsx`: раскадровка и сборка мультика (в Studio: `Kids-Max` -> `Lyova-Garage`, `Lyova-Full`).
- `scripts/merge_dialogs.py` (склейка озвучки), `scripts/camera_motion.py` (операторский анализ референса), `scripts/cutout.py`.
- Данные: `data/lyova-garage.json`, `data/lyova-part2.json` (реплики), `data/voices-lyova.json` (голоса); `public/lyova/` (картинки героев и фонов, звуки, музыка, озвучка).
- Картинки: `~/Desktop/монтаж/лева мультик/мультик-сборка/` (папки гараж-раунд2, финал-раунд3 и др.).
- Выходные файлы: `~/Movies/Ролики/kids-max/` (гараж v1, v2; полный мультик v1) и копии в папке «лева мультик» на Рабочем столе.


## Добавлено 26.10.2026
- `docs/formats/`: карта четырёх форматов (A ультра, B обычный, C анимация кодом, D Blender), общие правила, `chats-and-memory.md`; полный комплект для формата A в `docs/formats/ultra-montage/` (README, rules, pitfalls, tests-log). Документы B, C, D пока остаются в `docs/projects/` и `docs/shared/`, на них ссылки из карты.
- Код ультра-монтажа: `src/ultra/` (в Studio `Ultra-Vlad` первым, пробы в папке `Ultra-tests`); скрипты `make_matte.py`, `track_plane.py`, `pick_text_colors.py`; модели `models/rvm_mobilenetv3_fp32.onnx`, `models/voice-chain-outdoor.txt`.
- Studio: старое собрано в папку `Archive` (Mult-tests, Sandbox, New-format, Fonts, Old-videos, Classic-split, Experiments-style); `Reels-Church` содержит `Church-Memes` и `Proba2-80`.
- `~/Desktop/монтаж/CLAUDE.md`: указатель на проект для чатов, открытых в этой папке.
