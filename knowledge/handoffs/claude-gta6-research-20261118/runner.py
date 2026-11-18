"""Ограниченное исследование GTA VI для явно запрошенной ночной карусели; результат изолирован."""
import subprocess,json
from pathlib import Path
from datetime import datetime
ROOT=Path('/Users/darabakaneva/content-factory');JOB=Path(__file__).resolve().parent
state={'status':'running','started':datetime.now().astimezone().isoformat()};(JOB/'process.json').write_text(json.dumps(state,indent=2))
try:
 with (JOB/'events.jsonl').open('a') as out,(JOB/'stderr.log').open('a') as err:
  r=subprocess.run(['claude','-p','--model','sonnet','--strict-mcp-config','--output-format','stream-json','--verbose','--permission-mode','dontAsk','--allowedTools','Read','Glob','Grep','WebSearch','WebFetch',f'Write(/{JOB}/**)',f'Edit(/{JOB}/**)'],input=(JOB/'TASK.md').read_text(),text=True,cwd=ROOT,stdout=out,stderr=err,timeout=1500)
 state.update(status='finished' if r.returncode==0 else 'failed',returncode=r.returncode)
except Exception as e:state.update(status='failed',error=str(e))
state['finished']=datetime.now().astimezone().isoformat();(JOB/'process.json').write_text(json.dumps(state,ensure_ascii=False,indent=2))
