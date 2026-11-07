"""Реестр шагов конвейера: название → чем и как запускать существующий скрипт (скрипты не переписаны).

Каждый шаг запускается одинаково: нужный интерпретатор, папка движка, аргументы как у самого скрипта; в Базу пишутся
job.started / job.finished | job.failed (время, код выхода, хвост вывода). Этим пользуются команда `tools/factory run <шаг>`,
очередь задач (queue.py) и позже Студия. Список и назначение шагов: knowledge/architecture/cli-v1.md, аудит кода §2.1.
"""
from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from . import events as E
from .paths import ENGINE, FACTORY, PYTHON


@dataclass(frozen=True)
class Step:
    group: str
    script: str  # путь от engine/remotion (или от дома, если начинается с «/»)
    help: str
    kind: str = "py"  # py | zsh | node
    paid: bool = False  # платный шаг: без «да» на трату не запускается
    pre: tuple[str, ...] = ()  # постоянные первые аргументы (команда tools/factory: «fetch», «analyze ref»…)

    def argv(self, args: list[str]) -> list[str]:
        path = str(FACTORY / self.script[1:]) if self.script.startswith("/") else self.script
        head = {"py": [str(PYTHON), "-s"], "zsh": ["zsh"], "node": ["node"]}[self.kind]  # -s, не -I: скрипту нужны соседние модули
        return [*head, path, *self.pre, *args]


STEPS: dict[str, Step] = {
    # разбор
    "transcribe": Step("разбор", "scripts/gigaam_transcribe.py", "слова с таймингами (русский, GigaAM): <видео> <слова.json>"),
    "vad": Step("разбор", "scripts/vad_segments.py", "где речь (Silero VAD): <видео> [пауза_мс] [запас_мс]"),
    "faces": Step("разбор", "scripts/detect_faces.py", "где лицо по кадрам (для подписей)"),
    "faces-xy": Step("разбор", "scripts/tools/faces_xy.py", "лицо по кадрам 2 к/с → JSON для plan['faces']"),
    "camera": Step("разбор", "scripts/camera_motion.py", "движение камеры по планам: <видео> <cuts.txt> <выход.json>"),
    "plane": Step("разбор", "scripts/track_plane.py", "трекинг плоскости (слово в сцене)"),
    "voices-transcribe": Step("разбор", "scripts/transcribe_voices.py", "расшифровка голосовых из экспорта чата: <папка> <выход>"),
    # нарезка
    "cut": Step("нарезка", "scripts/make_cuts.py", "паузы → куски в src/data/cuts.ts: <имена>"),
    "cut-nata": Step("нарезка", "scripts/make_nata_cut.py", "нарезка «как Ната» по VAD: <имя> <клипы…> (CUT_DIR=…)"),
    "prep-clip": Step("нарезка", "scripts/prep_clip.py", "один клип-монолог: <папка> <клип> '[[от,до],…]'"),
    "prep-reel": Step("нарезка", "scripts/prep_reel.py", "ролик из нескольких клипов: <папка> <имя> <клип1,клип2> ['{…}']"),
    "cut-vlad": Step("нарезка", "scripts/make_vlad_cut.py", "чистовая нарезка говорящего: <слова.json> <src> <dst> <cuts.json>"),
    "cut-kurchanov": Step("нарезка", "scripts/kurchanov_cuts.py", "нарезка «Курчанов» по звуку"),
    "tighten": Step("нарезка", "scripts/tighten_pauses.py", "дорезать паузы в нарезанном: см. --help скрипта"),
    "smooth": Step("нарезка", "scripts/rebuild_cut_smooth.py", "мягкие звуковые стыки: <имя> [затухание_мс]"),
    "crop": Step("нарезка", "scripts/make_vertical_crop.py", "16:9 → 9:16 за лицом: <src> <от> <до> <имя>"),
    # план
    "plan": Step("план", "scripts/plans/{name}.py", "замысел ролика по его плану: имя плана (b1, t2, yes…)"),
    "inserts": Step("план", "scripts/plan_inserts2.py", "план вставок по смыслу речи"),
    "score": Step("план", "/tools/score.py", "партитура из плана: <план.json> [--title] [--out SCORE.md]"),
    # ассеты
    "stock": Step("ассеты", "scripts/stock_pick.py", "стоки Mixkit по словам"),
    "pixabay": Step("ассеты", "scripts/pixabay_search.py", "картинки Pixabay"),
    "pixabay-video": Step("ассеты", "scripts/pixabay_videos.py", "видео Pixabay"),
    "meme": Step("ассеты", "scripts/meme_fetch.py", "мемы Tenor по запросу"),
    "meme-prep": Step("ассеты", "scripts/meme_prep.py", "подготовка мемов (срез знаков, 30 к/с)"),
    "sfx": Step("ассеты", "scripts/meme_sfx.py", "звук с myinstants, −18 LUFS"),
    "library": Step("ассеты", "scripts/build_library.py", "раскладка библиотеки вставок"),
    "cutout": Step("ассеты", "scripts/cutout.py", "вырезка фона (rembg)"),
    "matte": Step("ассеты", "scripts/make_matte.py", "маска человека (RVM)"),
    "beauty": Step("ассеты", "scripts/nata_beauty.py", "цвет и мягкая кожа: <вход> <выход>"),
    "text-colors": Step("ассеты", "scripts/pick_text_colors.py", "цвет слов по фону"),
    "screen": Step("ассеты", "scripts/tools/finder_record.py", "запись экрана папки в Finder"),
    # голос
    "voice-fish": Step("голос", "scripts/make_dialog_fish.py", "озвучка диалога Fish (платно)", paid=True),
    "voice-edge": Step("голос", "scripts/make_dialog_edge.py", "озвучка Edge TTS (проба, бесплатно)"),
    "align": Step("голос", "scripts/align_captions.py", "подписи по реальной речи озвучки"),
    "voice-merge": Step("голос", "scripts/merge_dialogs.py", "склейка двух дорожек озвучки"),
    # рендер
    "draft": Step("рендер", "scripts/render_draft.sh", "черновик 540×960: <Композиция> [имя]", "zsh"),
    "render": Step("рендер", "scripts/render_reel.sh", "полный рендер + −14 LUFS: <Композиция> <имя>", "zsh"),
    "deliver": Step("рендер", "scripts/render_deliver.sh", "в iCloud «готовые» + 720p: <Композиция> <имя> [потоки] [порт]", "zsh"),
    "cards": Step("рендер", "scripts/render_cards.mjs", "карточки ProRes с альфой", "node"),
    # проверки (Проверяющий)
    "check-inserts": Step("проверка", "scripts/check_inserts.mjs", "не дольше N с без вставки: <имя> [план] [макс_с]", "node"),
    "check-pauses": Step("проверка", "scripts/check_pauses.mjs", "паузы в готовом по словам: <имя>", "node"),
    "flashscan": Step("проверка", "scripts/tools/flashscan.py", "мигание между вставками: <готовый.mp4>"),
    # приём
    "inbox-sync": Step("приём", "scripts/sync_transcribe.sh", "клипы из iCloud «входящие» → inbox + расшифровка", "zsh"),
    "album": Step("приём", "scripts/icloud_shared_album.py", "общий альбом iCloud по ссылке"),
    # команды завода в очереди (кнопки Студии): у fetch свой шлагбаум трат — Instagram только с --approve-spend
    "fetch": Step("приём", "/tools/factory", "скачать по ссылке в library/refs + реф в Базу: <ссылка> [--style style:…] [--shelf youtube] [--approve-spend]",
                  "zsh", pre=("fetch",)),
    "analyze-ref": Step("приём", "/tools/factory", "разбор рефа (мудборд, планы, камера, речь) → Базу: <ref:…> [--lang ru] [--force]",
                        "zsh", pre=("analyze", "ref")),
    "read-ref": Step("приём", "/tools/factory", "читалка рефа (подписи, текст, лица, удары звука по времени) → Базу: <ref:…> [--force]",
                     "zsh", pre=("analyze", "read")),
    "rebuild": Step("рендер", "/tools/factory", "пересобрать ролик по выбору пользователя (без Claude): <video:…> [--work <заказ>]",
                    "zsh", pre=("video", "rebuild")),
    "footage": Step("приём", "/tools/factory", "разбор исходников папки → projects/<п>/footage + Базу: <папка> --project <п>",
                    "zsh", pre=("footage",)),
}


class StepError(RuntimeError):
    pass


class SpendRequired(StepError):
    """Платный шаг без «да» на трату (код выхода 3)."""


def _abs(arg: str) -> str:
    """Шаг запускается из папки движка: путь, существующий относительно места вызова, делаем абсолютным
    (выходной файл — если существует его папка). Имена (b1) и пути «от корня движка» из описаний скриптов не трогаем."""
    if "/" not in arg or arg.startswith("-") or Path(arg).is_absolute():
        return arg
    here, engine = Path.cwd() / arg, ENGINE / arg
    if here.exists() or (here.parent.exists() and not engine.parent.exists()):
        return str(here.resolve())
    return arg


def resolve(name: str, args: list[str], approve_spend: bool = False) -> tuple[Step, list[str]]:
    """Проверить шаг до запуска (и до постановки в очередь): есть ли, платный ли, указан ли план."""
    step = STEPS.get(name.split(":")[0])
    if not step:
        raise StepError(f"нет шага {name}; есть: {', '.join(sorted(STEPS))}")
    if step.paid and not approve_spend:
        raise SpendRequired(f"шаг {name} платный — нужен --approve-spend")
    if "{name}" in step.script:  # plan <имя плана> или plan:<имя>
        plan = name.partition(":")[2] or (args.pop(0) if args else "")
        if not plan:
            raise StepError("укажите план: tools/factory run plan <имя>")
        step = replace(step, script=step.script.format(name=plan))
    return step, args


def run(name: str, args: list[str], *, approve_spend: bool = False, actor: str = "script:factory run") -> dict[str, Any]:
    """Запустить шаг, записать события задачи. Возвращает {code, seconds, stdout_tail, stderr_tail, job}."""
    step, args = resolve(name, list(args), approve_spend)
    args = [_abs(a) for a in args]
    job = f"job:{time.strftime('%Y%m%d-%H%M%S')}-{name.replace(':', '-')}"
    E.emit("job.started", job, {"step": name, "args": args}, actor=actor)
    t0 = time.monotonic()
    r = subprocess.run(step.argv(args), capture_output=True, text=True, cwd=ENGINE)
    sec = round(time.monotonic() - t0, 1)
    tail = lambda s: "\n".join(s.strip().splitlines()[-15:])  # noqa: E731
    if r.returncode == 0:
        E.emit("job.finished", job, {"step": name, "outputs": [], "seconds": sec, "stdout_tail": tail(r.stdout)}, actor=actor)
    else:
        E.emit("job.failed", job, {"step": name, "error": tail(r.stderr) or tail(r.stdout), "code": r.returncode,
                                   "seconds": sec}, actor=actor)
    return {"code": r.returncode, "seconds": sec, "stdout_tail": tail(r.stdout), "stderr_tail": tail(r.stderr), "job": job}
