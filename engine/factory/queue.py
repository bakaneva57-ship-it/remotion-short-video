"""Очередь задач завода: шаги конвейера (pipeline.STEPS) в фоне, по одному за раз (у Mac мало памяти для рендеров).

Huey + SQLite (.cache/queue.sqlite), без отдельного сервера; при переезде на сервер тот же код переключается на Redis/Postgres
(knowledge/architecture/cli-v1.md). Обработчик: `tools/factory jobs worker` (держать запущенным, например в фоне);
поставить: `tools/factory jobs add <шаг> [аргументы]`; смотреть: `tools/factory jobs list`. Ход задач пишется в Базу
(job.started / finished / failed) самим шагом.
"""
from __future__ import annotations

from typing import Any

from huey import SqliteHuey

from . import pipeline
from .paths import CACHE

CACHE.mkdir(parents=True, exist_ok=True)
huey = SqliteHuey("factory", filename=str(CACHE / "queue.sqlite"))


@huey.task(context=True)
def run_step(name: str, args: list[str], approve_spend: bool = False, task=None) -> dict[str, Any]:
    return pipeline.run(name, args, approve_spend=approve_spend, actor=f"script:factory queue {task.id[:8]}")


def add(name: str, args: list[str], approve_spend: bool = False) -> str:
    pipeline.resolve(name, list(args), approve_spend)  # те же проверки, что у run: ошибка сразу, а не в обработчике
    return run_step(name, args, approve_spend).id


def worker() -> bool:
    """Обработчик очереди: одна задача за раз. Второй обработчик не запускается (замок .cache/worker.lock) — иначе
    два рендера шли бы одновременно. Возвращает False, если обработчик уже работает."""
    import fcntl
    from huey.consumer import Consumer
    lock = open(CACHE / "worker.lock", "w")  # держится открытым до выхода процесса
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    Consumer(huey, workers=1, worker_type="thread").run()
    return True


def waiting() -> list[dict[str, Any]]:
    return [{"id": t.id, "step": t.args[0], "args": t.args[1]} for t in huey.pending()]


def result(task_id: str) -> Any:
    """Результат задачи; если задача упала — {"error": причина}."""
    from huey.exceptions import TaskException
    try:
        return huey.result(task_id, preserve=True)
    except TaskException as e:
        return {"error": str(e.metadata.get("error") or e)}
