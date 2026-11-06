"""Перенос папок из iCloud (Рабочий стол) в дом без зависаний: скачать → убедиться, что всё на диске → переместить.

Запуск:  nohup python3 -u tools/move_from_icloud.py <план.json> [--hours 12] [--reserve-gb 8] >> archive/move-from-icloud.log &
  план.json: [["<откуда>", "<куда>"], ...] (пути с ~). Пример: tools/move-plan-2026-11-03.json.
Сразу ставит все папки в очередь `brctl download`, потом раз в минуту обходит список: папку без облачных (dataless)
файлов переносит `mv`, если после этого на диске останется не меньше --reserve-gb. Через --hours остаток остаётся
в iCloud (строки LEFT). Повторный запуск безопасен: перенесённые папки пропускаются. Ничего не удаляется.
Журнал: строки OK / SKIP / WAIT (раз в 15 мин) / LEFT / DONE.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SF_DATALESS = 0x40000000


def scan(p: Path) -> tuple[int, int]:
    """(логический размер, число облачных файлов)."""
    size = dataless = 0
    files = [p] if p.is_file() else [Path(r) / f for r, _, fs in os.walk(p) for f in fs]
    for f in files:
        try:
            st = os.lstat(f)
        except OSError:
            continue
        size += st.st_size
        if st.st_flags & SF_DATALESS:
            dataless += 1
    return size, dataless


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("plan")
    ap.add_argument("--hours", type=float, default=12.0, help="сколько всего ждать облако, потом остаток остаётся в iCloud")
    ap.add_argument("--reserve-gb", type=float, default=8.0)
    a = ap.parse_args()
    pending = [(Path(s).expanduser(), Path(d).expanduser()) for s, d in json.loads(Path(a.plan).read_text())]
    def ask_download(src: Path) -> None:
        # brctl download на папку иногда ничего не качает (7.11: 2 ч без единого файла) — просим каждый облачный файл отдельно
        subprocess.run(["brctl", "download", str(src)], capture_output=True)
        for f in ([src] if src.is_file() else [Path(r) / n for r, _, fs in os.walk(src) for n in fs]):
            try:
                if os.lstat(f).st_flags & SF_DATALESS:
                    subprocess.run(["brctl", "download", str(f)], capture_output=True)
            except OSError:
                pass

    for src, _ in pending:
        ask_download(src)
    t0, last_report = time.time(), 0.0
    while pending and time.time() - t0 < a.hours * 3600:
        rest = []
        for src, dst in pending:
            if not src.exists():
                print(f"SKIP нет папки (уже перенесена?): {src}", flush=True)
                continue
            if dst.exists():
                print(f"SKIP место занято: {dst}", flush=True)
                continue
            size, dl = scan(src)
            if dl:
                ask_download(src)
                rest.append((src, dst))
                continue
            if shutil.disk_usage(Path.home()).free - size < a.reserve_gb * 1e9:
                print(f"SKIP мало места: {src.name} {size / 1e9:.2f} ГБ", flush=True)
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["mv", str(src), str(dst)], check=True)
            print(f"OK {time.strftime('%H:%M')} {src} → {dst} ({size / 1e9:.2f} ГБ)", flush=True)
        pending = rest
        if time.time() - last_report > 900:
            print(f"WAIT {time.strftime('%H:%M')} ждут облако: " + ", ".join(f"{s.name}({scan(s)[1]})" for s, _ in pending), flush=True)
            last_report = time.time()
        if pending:
            time.sleep(60)
    for src, _ in pending:
        print(f"LEFT осталось в iCloud: {src}", flush=True)
    print("DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
