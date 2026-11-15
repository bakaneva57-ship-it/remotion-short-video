# Каждое её нажатие в Студии → исполнитель (v0.1, 15.11.2026)

Её слова 15.11: «мне очень важно, чтобы все мои тыкания на кнопку считывались. И выполнялись потом» (карточка `t-every-click-read`).
Сверка по коду `engine/factory/api.py`: каждое нажатие пишет событие в Базу (`actor: user`). Ниже — кто его исполняет.
Всё её видно Claude одной командой `tools/factory note news` (все типы, не только правки).

| Кнопка в Студии | Событие | Файл меняется сразу | Исполнитель | Дыра? |
|---|---|---|---|---|
| Ролик: Лучший / Хороший / Нормальный | decision.recorded kind mark | — | **`tools/factory video finals --loop`** — сам собирает чистовик (с 15.11) | закрыта |
| Ролик: Перемонтировать | decision.recorded kind mark=redo | — | `factory clicks` → Claude | **была: никто** |
| Ролик: Не берём | decision.recorded kind mark=drop | — | ничего не нужно (ролик не выкладываем) | — |
| Ролик: Убрать / Вернуть | decision.recorded kind hidden | — | Студия сама (списки) | — |
| Ролик: шрифт | decision.recorded kind font | — | `factory clicks` → Claude пересобирает | **была: никто** |
| Ролик: субтитры размер/шрифт + «Пересобрать» | decision.recorded kind captions | montage.json | `video rebuild` (кнопка) | — |
| Ролик: правка текстом (Отправить) | feedback.said | comments | `note pending` → Claude, `note resolve` | — |
| Ролик: ответ на вопрос Claude | question.answered | — | autopilot / work → Claude | — |
| Вставки: Да / Убрать | decision.recorded kind insert_pick | inserts.plan.json | `etot_build` читает verdict | — |
| Вставки: Своя (текст) | decision.recorded kind insert_pick, verdict own | inserts.plan.json | `factory clicks` → Claude ищет её вставку | **была: никто** |
| Нарезка: правка | clip.note | notes | `note pending`, дежурный | — |
| Нарезка: правка всем | clip.note | — | `note pending` | — |
| Нарезка: оценка | clip.mark | — | `factory clicks` (redo → Claude) | **была: никто** |
| Нарезка: этап | clip.stage | — | Студия сама (показ) | — |
| Нарезка: брать / пропустить / позже | clip.decision | — | `factory clicks` (take → собрать) | **была: никто** |
| Нарезка: правка расшифровки | clip.transcript_edit | words.edited.json | `etot_build`, `clip_edl` читают файл | — |
| Стиль: создать / имя / цвет | style.created / renamed / versioned | — | `style list`, Студия | — |
| Правило: утвердить / отклонить | rule.approved / rejected | — | `rules.py` | — |
| План: статус, колонка, колонки | decision.recorded kind plan | plan.json | Студия сама | — |
| Пузырь «Идеи и задачи» | decision.recorded kind idea | plan.json (`raw: true`) | Claude в начале ответа → SMART | — |
| «Отдать в работу» / «Разобрать» | work.requested | — | `work wait` → дежурный | — |

## Что сделано
- `video finals --loop` — оценка «нормальный» и выше → чистовик без чата.
- `tools/factory clicks` — список её нажатий **без исполнителя** (redo, шрифт, своя вставка, нарезка «брать», оценка нарезки
  «перемонтировать»), которые ещё не отработаны (нет черновика новее нажатия). Читать в начале чата рядом с `note pending`.

## Что ещё не сделано
- `clicks` пока показывает, а не исполняет: исполняет Claude (дирижёр). Автосборка для redo — нельзя без вкуса.
