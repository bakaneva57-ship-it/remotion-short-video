# scripts/ — опись скриптов движка (4.11.2026)

**Ядро конвейера** = реестр шагов `engine/factory/pipeline.py` (`STEPS`, 44 шага). Запуск: `tools/factory run <шаг> …`
или в очереди `tools/factory jobs add <шаг> …` — так шаги пишут ход в Базу. Список: `tools/factory run --list`.
Подробно, что зачем: `knowledge/AUDIT-code-2026-11-04.md` §2.

Пути — только из `paths.py` / `paths.sh` (`FACTORY`, `ENGINE`, `BASE`, `CACHE`, `WORK`…). Временные файлы — в `WORK`
(`engine/remotion/work/`, вне git), не в `/tmp` (исправлено 4.11 в 8 скриптах).

## Разовые скрипты роликов (в ядро не входят, нужны только для пересборки)
Физически не перенесены: у большинства корень движка считается от их места (`Path(__file__).parent.parent`) или они импортируют
`paths` из этой папки, а проверить без исходников старых роликов нельзя (79 ссылок в документах). Решение 4.11 — опись, не переезд.

| Проект | Скрипты |
|---|---|
| `kurchanov` | `build_kurchanov.py` (v1, заменён), `build_kurchanov2.py` (финал v8), `kurchanov_cards.py` / `2` / `3`, `kurchanov_cuts.py`, `kurchanov_plan.py`, `kurchanov_insta_card.py`, `kurchanov_khaby_triple.py` |
| `dadaria-reels` | `b1_assets.py`, `b23_assets.py`, `nata_assets.py`, планы `plans/*.py` (по одному на ролик) |
| `crypto-test` | `make_crypto_hook.py` |
| `blender-dialog` | `make_blender_dialog_data.py` |
| `first-tests` («Слёзы») | `rebuild_media.sh` |
| `avtomontazh-reel` | `render_cards.mjs` |

## Кандидаты в архив (ждут «да» пользователя; переносятся в `archive/`, не удаляются)
| Файл | Почему |
|---|---|
| `make_dialog.py` | тестовая озвучка диалога голосом macOS «Милена» → `public/mult/dialog.wav`; первая проба до Edge TTS и Fish, нигде не используется |
| `make_dialog3.py` | озвучка Edge TTS, почти копия `make_dialog_edge.py` (другие реплики, выход `dialog3`) |
| `plan_inserts.py` | первая версия плана вставок по смыслу, заменена `plan_inserts2.py` |
| `engine/blender/vibe/mixamo_test.py` | проверка переноса движения Mixamo на скелет героини (3D «День/Год»), нигде не упомянут |
| `engine/blender/vibe/get_polyhaven.py` | скачивание бесплатных (CC0) текстур и HDRI с Poly Haven для сцен Blender, нигде не упомянут |
| `engine/blender/lift/set_draft.py` | черновое качество рендера лифта: 50 % размера, 8 сэмплов, каждый второй кадр; нигде не упомянут |
