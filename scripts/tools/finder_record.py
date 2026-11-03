"""Настоящая запись экрана папки в Finder для вставок («не пустые оболочки, реальные наши папки», 29.10.2026).

Открывает НОВОЕ окно Finder (окна пользователя не трогает), значки крупно, пишет видео только в границах окна,
по ходу записи заходит во вложенные папки, потом закрывает своё окно.
Запуск: .venv/bin/python -I scripts/tools/finder_record.py <out.mov> <секунд> <папка> [<через_с> <вложенная папка> ...]
Нужно разрешение «Запись экрана» для VS Code.
"""

import os
import subprocess
import sys
import time

# точки экрана 1440x900, выше Dock; FR_BOX="x,y,w,h" меняет окно (широкое 760x428 под WIDE_BOX: значки крупнее, меньше пустого)
X, Y, W, H = (int(v) for v in os.environ.get("FR_BOX", "470,40,500,760").split(","))
ICON = int(os.environ.get("FR_ICON", "96"))


def osa(script: str) -> str:
    return subprocess.run(["osascript", "-e", script], capture_output=True, text=True, check=True).stdout.strip()


def main() -> None:
    out, seconds, first = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    steps = [(float(sys.argv[i]), sys.argv[i + 1]) for i in range(4, len(sys.argv), 2)]
    wid = osa(f'''tell application "Finder"
set w to make new Finder window to (POSIX file "{first}" as alias)
set current view of w to icon view
set icon size of icon view options of w to {ICON}
set arrangement of icon view options of w to arranged by name
set toolbar visible of w to true
set sidebar width of w to 0
set bounds of w to {{{X}, {Y}, {X + W}, {Y + H}}}
activate
set b to bounds of w
return (id of w as text) & "," & (item 1 of b as text) & "," & (item 2 of b as text) & "," & (item 3 of b as text) & "," & (item 4 of b as text)
end tell''')
    wid, x1, y1, x2, y2 = wid.split(",")  # настоящие границы: Finder может не дать сузить окно
    print("моё окно", wid, x1, y1, x2, y2, flush=True)
    time.sleep(3)  # миниатюры успевают подгрузиться
    region = f"-R{x1},{y1},{int(x2) - int(x1)},{min(int(y2), 830) - int(y1)}"
    rec = subprocess.Popen(["screencapture", "-x", "-v", "-V", str(seconds), region, out])
    t0 = time.time()
    try:
        for at, path in steps:
            time.sleep(max(0, at - (time.time() - t0)))
            osa(f'tell application "Finder" to set target of Finder window id {wid} to (POSIX file "{path}" as alias)')
        rec.wait()
    finally:
        osa(f'tell application "Finder" to close Finder window id {wid}')
    print(out)


if __name__ == "__main__":
    main()
