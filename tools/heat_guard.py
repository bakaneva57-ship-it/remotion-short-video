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


def reasons(ignore_pid: int | None = None) -> list[str]:
    """Почему сейчас нельзя рендерить; пусто — можно."""
    why = []
    batt = _out(["pmset", "-g", "batt"])
    # 17.11 её ответ на карточке: «ставь и на батарее норм» — батарея больше не стоп, только низкий заряд (< 20 %)
    pct = re.search(r"(\d+)%", batt or "")
    if batt and "AC Power" not in batt and pct and int(pct.group(1)) < 20:
        why.append(f"Mac на батарее, заряд {pct.group(1)} %")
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
    if others:
        why.append(f"идёт другой рендер ({len(others)} проц.)")
    return why


def wait_ok(poll: int = 20, say_every: int = 60) -> None:
    """Блокирует, пока reasons() не пуст. HEAT_GUARD=off — сразу выйти."""
    if os.environ.get("HEAT_GUARD") == "off":
        return
    last = 0.0
    while why := reasons():
        if time.time() - last >= say_every:
            print("сторож нагрева: жду — " + "; ".join(why), file=sys.stderr, flush=True)
            last = time.time()
        time.sleep(poll)


if __name__ == "__main__":
    if "--wait" in sys.argv:
        wait_ok()
        sys.exit(0)
    w = reasons()
    print("можно рендерить" if not w else "нельзя: " + "; ".join(w))
    sys.exit(1 if w else 0)
