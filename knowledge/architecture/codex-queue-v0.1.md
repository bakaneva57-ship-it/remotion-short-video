# Очередь Codex v0.1 (19.11)

Её слова 19.11: «мне нужно, чтобы Codex подчинялся тебе, а не только когда я скажу». Работает и когда у Claude кончился лимит.

## Как устроено
- **Задание = файл** `knowledge/queue/NNN-<кратко>.md` (в git). Шапка:
  ```
  ---
  from: claude
  status: new        # new → running → done | failed
  needs_chrome: no   # yes → после Codex PNG/QA/Критика делает Claude (у Codex нет Chrome)
  ---
  <задание: что сделать, какие файлы, как проверить, куда писать итог>
  ```
- **Служба** launchd `local.content-factory.codex-queue` раз в 10 минут запускает `tools/codex_queue.py`:
  берёт самый старый `status: new` → ставит `running` → `codex exec -C ~/content-factory -s workspace-write` с текстом задания
  + общей шапкой (AGENTS.md, вкус, первая строка лога — ACK, итог в `knowledge/sessions/HANDOFF-<дата>-CODEX-<имя>.md`) →
  лог `knowledge/sessions/codex-logs/queue-<имя>.log` → `done`/`failed` с кодом выхода → событие `job.finished`/`job.failed`
  в Базу (`FACTORY_ACTOR=codex`, видно в Студии).
- **Один исполнитель за раз.** Файловый замок удерживается на всю серию. После успешного задания служба сразу берёт следующее. Пустая очередь, ошибка или достижение суточного ограничения заканчивают серию. Если задание упало, остальные ждут следующего запуска службы. Фактическое ограничение хранится в `PER_DAY`. Команда `run --once` выполняет одно задание, `run --dry` показывает первое.
- Claude кладёт задания сам (`tools/codex_queue.py add "<кратко>" <файл-с-текстом>`), проверяет итог кадрами и сам гасит правки. «Сделано» в логе Codex ≠ сделано — проверка Claude.

## Шаги
1. Скрипт: add / list / run-one / --dry. Проверка: `--dry` показывает, что запустил бы. ✅ 19.11
2. Служба launchd (как Threads). Проверка: `launchctl list | grep codex-queue`. ✅ 19.11
3. Студия: строка очереди на «Плане». Открыто.
