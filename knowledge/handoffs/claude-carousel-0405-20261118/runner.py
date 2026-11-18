"""Явно разрешённая параллельная доработка04/05; Codexвладеет03иобщими модулями."""
import subprocess,json,os
from pathlib import Path
from datetime import datetime
ROOT=Path('/Users/darabakaneva/content-factory');JOB=Path(__file__).resolve().parent
state={'status':'running','started':datetime.now().astimezone().isoformat()};(JOB/'process.json').write_text(json.dumps(state,indent=2));env=os.environ.copy();env['CAROUSEL_QA_PORT']='9364'
scopes=[JOB,ROOT/'projects/dadaria-reels/carousels/04-zavod',ROOT/'projects/dadaria-reels/carousels/05-voprosy-dlya-pary',ROOT/'projects/dadaria-reels/videos/carousel-04',ROOT/'projects/dadaria-reels/videos/carousel-05']
allowed=['Read','Grep','Glob','Bash(engine/remotion/.venv/bin/python:*)','Bash(python3:*)','Bash(node:*)','Bash(osascript:*)','Bash(sips:*)']+[f'{tool}(/{scope}/**)' for tool in ['Write','Edit'] for scope in scopes]
try:
 with (JOB/'events.jsonl').open('a') as out,(JOB/'stderr.log').open('a') as err:
  r=subprocess.run(['claude','-p','--model','sonnet','--strict-mcp-config','--output-format','stream-json','--verbose','--permission-mode','dontAsk','--allowedTools',*allowed],input=(JOB/'TASK.md').read_text(),text=True,cwd=ROOT,env=env,stdout=out,stderr=err,timeout=2400)
 state.update(status='finished' if r.returncode==0 else 'failed',returncode=r.returncode)
except Exception as e:state.update(status='failed',error=str(e))
state['finished']=datetime.now().astimezone().isoformat();(JOB/'process.json').write_text(json.dumps(state,ensure_ascii=False,indent=2))
