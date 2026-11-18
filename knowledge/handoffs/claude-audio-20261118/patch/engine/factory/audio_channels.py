#!/usr/bin/env python3
"""Проверка каналов всей дорожки, без даунмикса. Автоисправление предназначено только для исходного голоса до микса.

check <file> [--json]: 0 ok, 3 fixable, 4 blocked/decode error, 5 silence.
fix <source> <new-output>: копирует видео и дублирует единственный активный канал; существующий выход не перезаписывает.
Намеренную панораму, частичные и чередующиеся провалы автоматически не исправляет.
"""
from __future__ import annotations
import json
import subprocess
import sys
import threading
from collections import deque
from pathlib import Path
import numpy as np

SR = 16000
WIN_S = 0.1
ACTIVE_DB = -50.0
DEAD_GAP_DB = 25.0
NOISE_FRAC = 0.02
EXIT = {'ok': 0, 'fixable': 3, 'blocked': 4, 'silent': 5}


def _error(f: Path, kind: str, detail: str, channels: int = 0) -> dict:
    return {'file': str(f), 'channels': channels, 'verdict': 'blocked', 'kind': kind, 'detail': detail}


def analyze(f: Path | str, seconds: float | None = None) -> dict:
    """Полный потоковый анализ, память ограничена блоком PCM. seconds — только диагностическая выборка.
    Экспортные filter_for/gate никогда не ограничивают длительность.
    """
    f = Path(f)
    if not f.is_file():
        return _error(f, 'missing_file', 'аудиофайл не существует')
    try:
        probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=channels', '-of', 'json', str(f)],
                               capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        return _error(f, 'probe_error', f'не удалось проверить дорожку: {e}')
    if probe.returncode:
        return _error(f, 'probe_error', 'ffprobe не смог прочитать файл: ' + probe.stderr[-300:])
    try:
        streams = json.loads(probe.stdout).get('streams', [])
        ch = int(streams[0]['channels']) if streams else 0
    except (ValueError, KeyError, TypeError):
        return _error(f, 'probe_error', 'неверный ответ ffprobe')
    if not ch:
        return _error(f, 'no_audio', 'нет звуковой дорожки')
    if ch not in (1, 2):
        return _error(f, 'unsupported_channels', f'{ch} каналов: автоматический выбор голосовой пары не подтверждён', ch)
    command = ['ffmpeg', '-v', 'error', '-i', str(f), '-map', '0:a:0', '-vn']
    if seconds is not None:
        if seconds <= 0:
            return _error(f, 'invalid_limit', 'длительность выборки должна быть положительной', ch)
        command += ['-t', str(seconds)]
    command += ['-ar', str(SR), '-f', 'f32le', '-']
    hop = int(SR * WIN_S)
    block_bytes = hop * ch * 4
    active_count = one_count = left_dead = right_dead = total_windows = frames = 0
    sums = np.zeros(5, dtype=np.float64)
    means = np.zeros(2, dtype=np.float64)
    first = last = None
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert process.stdout is not None and process.stderr is not None
        errors = deque(maxlen=8)
        def drain_errors():
            while True:
                part = process.stderr.read(4096)
                if not part: break
                errors.append(part)
        reader = threading.Thread(target=drain_errors, daemon=True)
        reader.start()
        pending = b'' 
        while True:
            chunk = process.stdout.read(block_bytes * 10)
            if not chunk:
                break
            pending += chunk
            count = len(pending) // block_bytes
            if not count:
                continue
            end = count * block_bytes
            pcm = np.frombuffer(pending[:end], dtype=np.float32).reshape(-1, ch).astype(np.float64)
            pending = pending[end:]
            if not np.isfinite(pcm).all():
                process.kill(); process.wait(); reader.join(timeout=5); process.stdout.close(); process.stderr.close()
                return _error(f, 'decode_error', 'декодер вернул некорректные отсчёты', ch)
            windows = pcm.reshape(count, hop, ch)
            db = 20 * np.log10(np.sqrt((windows * windows).mean(axis=1)) + 1e-9)
            active = db.max(axis=1) > ACTIVE_DB
            active_count += int(active.sum())
            if ch == 2:
                one = active & (np.abs(db[:, 0] - db[:, 1]) >= DEAD_GAP_DB)
                left_dead += int((one & (db[:, 0] < db[:, 1])).sum())
                right_dead += int((one & (db[:, 1] < db[:, 0])).sum())
                one_count += int(one.sum())
                indices = np.flatnonzero(one)
                if indices.size:
                    if first is None: first = (total_windows + int(indices[0])) * WIN_S
                    last = (total_windows + int(indices[-1]) + 1) * WIN_S
                if active.any(): means += db[active].sum(axis=0)
                x, y = pcm[:, 0], pcm[:, 1]
                sums += [x.sum(), y.sum(), np.dot(x, x), np.dot(y, y), np.dot(x, y)]
            total_windows += count
            frames += pcm.shape[0]
        code = process.wait()
        reader.join(timeout=5)
        stderr = b''.join(errors).decode(errors='replace')
        process.stdout.close()
        process.stderr.close()
    except OSError as e:
        return _error(f, 'decode_error', f'не удалось запустить декодер: {e}', ch)
    if code:
        return _error(f, 'decode_error', 'ffmpeg не смог декодировать дорожку: ' + stderr[-300:], ch)
    if pending:
        # Остаток <0,1с тоже учитываем; поздний второй канал нельзя потерять на хвосте.
        sample_bytes = ch * 4
        n = len(pending) // sample_bytes
        if n:
            tail = np.frombuffer(pending[:n * sample_bytes], dtype=np.float32).reshape(-1, ch).astype(np.float64)
            db = 20 * np.log10(np.sqrt((tail * tail).mean(axis=0)) + 1e-9)
            if db.max() > ACTIVE_DB:
                active_count += 1
                if ch == 2:
                    means += db
                    if abs(db[0] - db[1]) >= DEAD_GAP_DB:
                        one_count += 1
                        left_dead += int(db[0] < db[1]); right_dead += int(db[1] < db[0])
                        if first is None: first = total_windows * WIN_S
                        last = (frames + n) / SR
            if ch == 2:
                x, y = tail[:, 0], tail[:, 1]
                sums += [x.sum(), y.sum(), np.dot(x, x), np.dot(y, y), np.dot(x, y)]
            frames += n
    base = {'file': str(f), 'channels': ch, 'active_windows': active_count, 'analyzed_seconds': round(frames / SR, 3), 'limited': seconds is not None}
    if not active_count:
        return {**base, 'verdict': 'silent', 'kind': 'silent', 'detail': f'нет звучащих окон громче {ACTIVE_DB:g} дБ'}
    if ch == 1:
        return {**base, 'verdict': 'ok', 'kind': 'mono', 'detail': 'один корректный моно-канал: плеер воспроизводит его в обоих ушах'}
    fraction = one_count / active_count
    stats = {'one_sided_windows': one_count, 'one_sided_frac': round(fraction, 6), 'left_dead_windows': left_dead,
             'right_dead_windows': right_dead, 'mean_db_left': round(float(means[0] / active_count), 1),
             'mean_db_right': round(float(means[1] / active_count), 1)}
    if first is not None: stats['one_sided_span_s'] = [round(first, 3), round(last, 3)]
    if one_count == active_count and (not left_dead or not right_dead):
        side = 'left' if left_dead else 'right'; live = 'c1' if side == 'left' else 'c0'
        return {**base, **stats, 'verdict': 'fixable', 'kind': side + '_dead', 'dead': side,
                'filter': f'pan=stereo|c0={live}|c1={live}', 'detail': f'весь звучащий голос односторонний: мёртв {side} канал'}
    if fraction >= NOISE_FRAC:
        kind = 'channel_swap' if left_dead and right_dead else 'partial'
        return {**base, **stats, 'verdict': 'blocked', 'kind': kind,
                'detail': f'односторонний звук на {fraction:.1%} звучащих окон; частичные провалы/панораму автоматически не меняем'}
    sx, sy, xx, yy, xy = sums
    cov = xy - sx * sy / max(frames, 1)
    denominator = np.sqrt(max(0, xx - sx * sx / max(frames, 1)) * max(0, yy - sy * sy / max(frames, 1)))
    corr = cov / denominator if denominator else 0
    kind = 'dual_mono' if corr > .999 else 'stereo'
    return {**base, **stats, 'verdict': 'ok', 'kind': kind, 'detail': 'оба канала звучат; стерео сохраняется'}


def filter_for(f: Path | str) -> str:
    """Только для голосового исходника ДО смешивания музыки. Всегда весь переданный сегмент."""
    report = analyze(f)
    if report['verdict'] not in ('ok', 'fixable'):
        raise RuntimeError(f"звук {Path(f).name}: {report['detail']}")
    return report.get('filter', '')


def gate(f: Path | str, what: str = 'ролик') -> dict:
    """После экспорта — проверка без изменения звука. Ошибка/тишина также закрывает допуск."""
    report = analyze(f)
    if report['verdict'] != 'ok':
        raise RuntimeError(f"{what} не выдавать: {report['detail']} ({f})")
    return report


def fix(src: Path | str, dst: Path | str) -> dict:
    """Создаёт новый файл; исходник и существующий выход сохраняются."""
    src, dst = Path(src), Path(dst)
    if dst.exists() or src.resolve() == dst.resolve():
        raise RuntimeError('выход уже существует или совпадает с исходником; выбери новый путь')
    report = analyze(src)
    if report['verdict'] != 'fixable':
        raise RuntimeError('автоматическое исправление не разрешено: ' + report['detail'])
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-i', str(src), '-map', '0:v?', '-map', '0:a:0', '-af', report['filter'],
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(dst)], check=True)
    return gate(dst, 'исправленная копия')


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == 'check':
        report = analyze(argv[1]); print(json.dumps(report, ensure_ascii=False) if '--json' in argv else f"{report['verdict']}/{report['kind']}: {report['detail']}")
        return EXIT[report['verdict']]
    if len(argv) == 3 and argv[0] == 'fix':
        try:
            report = fix(argv[1], argv[2]); print(json.dumps(report, ensure_ascii=False)); return 0
        except (RuntimeError, subprocess.CalledProcessError) as e:
            print(f'НЕ ИСПРАВЛЕНО: {e}'); return 4
    print(__doc__); return 2

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
