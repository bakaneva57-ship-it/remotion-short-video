#!/usr/bin/env python3
"""Явно запрошенная передача ограниченной аудиозадачи Claude Code; журнал и возобновляемая сессия в knowledge/handoffs/."""
from __future__ import annotations
import json
import subprocess
import uuid
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOB = ROOT / 'knowledge/handoffs/claude-audio-20261118'

def main() -> int:
    status_path = JOB / 'process.json'
    previous = json.loads(status_path.read_text()) if status_path.exists() else {}
    session = previous.get('session') or str(uuid.uuid4())
    state = {'session': session, 'status': 'running', 'started': datetime.now().astimezone().isoformat(),
             'task': 't-mono-audio', 'job': str(JOB.relative_to(ROOT))}
    status_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n')
    # Полномочия не обходятся. В noninteractive режиме разрешены только эти инструменты.
    scope = '/' + str(JOB) + '/**'
    allowed = ['Read', 'Glob', 'Grep', f'Write({scope})', f'Edit({scope})',
               'Bash(ffmpeg:*)', 'Bash(ffprobe:*)', 'Bash(diff:*)',
               'Bash(engine/remotion/.venv/bin/python:*)', 'Bash(python3:*)']
    cmd = ['claude', '-p', '--model', 'sonnet', '--strict-mcp-config', '--output-format', 'stream-json',
           '--verbose', '--session-id', session, '--permission-mode', 'dontAsk', '--allowedTools', *allowed]
    prompt = (JOB / 'TASK.md').read_text()
    try:
        with (JOB / 'events.jsonl').open('a') as out, (JOB / 'stderr.log').open('a') as err:
            result = subprocess.run(cmd, input=prompt, text=True, stdout=out, stderr=err, cwd=ROOT, timeout=7200)
        state.update(status='finished' if result.returncode == 0 else 'failed', returncode=result.returncode)
    except Exception as e:
        state.update(status='failed', error=str(e))
    state['finished'] = datetime.now().astimezone().isoformat()
    state['acknowledged'] = (JOB / 'ACK.md').exists()
    state['result_available'] = (JOB / 'RESULT.json').exists()
    status_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n')
    return 0 if state['status'] == 'finished' else 1

if __name__ == '__main__':
    raise SystemExit(main())
