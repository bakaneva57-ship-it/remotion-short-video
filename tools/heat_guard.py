"""Сторож нагрева (t-heat-guard): перед тяжёлым рендером ждёт, пока Mac на зарядке, не перегрет и не занят другим рендером.

Решение пользователя 15.11 (карточка t-heat-guard): «Ночью рендер сам ждёт, если Mac горячий или не на зарядке; одна тяжёлая
задача за раз». Признаки берутся из встроенной macOS: `pmset -g batt` (зарядка), `pmset -g therm` (уровень перегрева),
`pgrep` (другой `remotion render`).
Запуск:
  python3 tools/heat_guard.py            # проверить один раз: код 0 — можно, 1 — нельзя (причина в выводе)
  python3 tools/heat_guard.py --wait     # ждать, пока можно (раз в 60 с пишет причину)
Из Python: `from heat_guard import wait_ok; wait_ok()`. Выключить: HEAT_GUARD=off.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time


def _out(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


# 17.11 её «давай»: черновики, которые она ждёт, — вперёд чистовиков. Черновик не ждёт идущий чистовик (тот уходит в
# самый низкий приоритет, renice 20), чистовик ждёт, пока идёт или ждёт хоть один черновик.
FINAL_MARKS = ("ЧИСТОВЫЕ", "render_deliver", "final_render", "-HQ", "ГОТОВЫЕ")
WAITING = "/tmp/heat_guard_drafts"


def _is_final(line: str) -> bool:
    return any(m in line for m in FINAL_MARKS)


def _drafts_waiting() -> int:
    n = 0
    for p in (os.listdir(WAITING) if os.path.isdir(WAITING) else []):
        try:
            os.kill(int(p), 0); n += 1
        except (OSError, ValueError):
            try: os.remove(os.path.join(WAITING, p))
            except OSError: pass
    return n


def reasons(ignore_pid: int | None = None, kind: str = "draft") -> list[str]:
    """Почему сейчас нельзя рендерить; пусто — можно. kind: draft (черновик ей) или final (чистовик)."""
    why = []
    batt = _out(["pmset", "-g", "batt"])
    # 17.11 её ответ на карточке: «ставь и на батарее норм» — батарея больше не стоп, только низкий заряд (< 20 %)
    pct = re.search(r"(\d+)%", batt or "")
    # 24.11 её слово: «чтобы работа не зависела от заряда вообще никогда» — заряд больше не стоп ни при каком проценте
    _ = (batt, pct)
    therm = _out(["pmset", "-g", "therm"])
    lvl = re.search(r"(?:Thermal|Performance) warning level\D*(\d+)", therm, re.I)
    if lvl and int(lvl.group(1)) > 0:
        why.append(f"перегрев (уровень {lvl.group(1)})")
    lim = re.search(r"CPU_Speed_Limit\s*=\s*(\d+)", therm)
    if lim and int(lim.group(1)) < 100:
        why.append(f"процессор приторможен до {lim.group(1)} %")
    me = {os.getpid(), os.getppid(), ignore_pid}
    others = [ln for ln in _out(["pgrep", "-fl", "remotion render"]).splitlines()
              if ln.split(" ", 1)[0].isdigit() and int(ln.split(" ", 1)[0]) not in me and "pgrep" not in ln]
    finals = [ln for ln in others if _is_final(ln)]
    drafts = [ln for ln in others if not _is_final(ln)]
    if drafts:
        why.append(f"идёт другой черновик ({len(drafts)} проц.)")
    if kind == "final":
        if finals:
            why.append(f"идёт другой чистовик ({len(finals)} проц.)")
        if (w := _drafts_waiting() - (1 if os.path.exists(f"{WAITING}/{os.getpid()}") else 0)) > 0:
            why.append(f"ждёт черновик ({w}) — он первый")
    elif finals and not drafts:
        for ln in finals:  # чистовик — в самый низкий приоритет, черновик идёт рядом
            subprocess.run(["renice", "20", "-p", ln.split(" ", 1)[0]], capture_output=True)
    return why


def wait_ok(poll: int = 20, say_every: int = 60, kind: str | None = None) -> None:
    """Блокирует, пока reasons() не пуст. HEAT_GUARD=off — сразу выйти. kind: draft/final (по умолчанию из HEAT_KIND или draft)."""
    if os.environ.get("HEAT_GUARD") == "off":
        return
    kind = kind or os.environ.get("HEAT_KIND", "draft")
    if kind == "draft":
        os.makedirs(WAITING, exist_ok=True)
        open(f"{WAITING}/{os.getpid()}", "w").close()
    last = 0.0
    while why := reasons(kind=kind):
        if time.time() - last >= say_every:
            print("сторож нагрева: жду — " + "; ".join(why), file=sys.stderr, flush=True)
            last = time.time()
        time.sleep(poll)


if __name__ == "__main__":
    if "--wait" in sys.argv:
        wait_ok(kind="final" if "--final" in sys.argv else None)
        sys.exit(0)
    w = reasons()
    print("можно рендерить" if not w else "нельзя: " + "; ".join(w))
    sys.exit(1 if w else 0)
