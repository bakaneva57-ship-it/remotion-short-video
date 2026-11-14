"""«Лента» ч2: текстовый проход Ультра без чужих вставок; JSON и ассеты, без рендера."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'engine'))
from factory.paths import ENGINE, PROJECTS, KNOWLEDGE

video_dir = Path(__file__).resolve().parent
d = PROJECTS / 'dadaria-reels/media/clip-inserts/ultra-lenta/01'
pub = ENGINE / 'public/etot/ultra-lenta-02'
pub.mkdir(parents=True, exist_ok=True)
for name in ['plan.json', 'montage.json', 'inserts.plan.json']:
    backup = d / name.replace('.json', '.before-text-v2.json')
    if not backup.exists():
        shutil.copy2(d / name, backup)

words = json.loads((d / 'words.json').read_text())
# Локальная повторная расшифровка прояснила испорченную фразу о детях.
replacement = [('Ну,',44.322,44.682),('это',44.682,44.802),('может',44.802,45.082),('к',45.082,45.202),('детям',45.202,45.522),('проскочить,',45.522,46.082),('да?',46.082,46.602)]
words = [w for w in words if not 44.25 <= w['startMs']/1000 < 46.60]
words += [dict(text=t,startMs=round(a*1000),endMs=round(b*1000),timestampMs=round((a+b)*500),confidence=1.,speechEndMs=round(b*1000)) for t,a,b in replacement]
words.sort(key=lambda x:x['startMs'])
fix = {'моженот':'может','испорченный.':'испорченная.','наколько,':'насколько,','мужскоя-женские,':'мужско-женские,','доматриваешь':'досматриваешь','шоурт-драмы,':'шорт-драмы,','комментаха.':'комментариях.','россии,':'России,'}
for w in words:
    w['text'] = fix.get(w['text'].strip(),w['text'].strip())
# Оговорка 104 с: убрать ложный старт «эту тупую», «тупые» → «эти тупые»
words = [w for w in words if not (104.0 <= w['startMs']/1000 <= 104.6 and w['text'] in ('эту','тупую'))]
for w in words:
    if 104.8 <= w['startMs']/1000 <= 105.2 and w['text'] == 'тупые':
        w['text'] = 'эти тупые'

def censor(text):
    for pattern, sub in [('пиздец','п*здец'),('ёбаный','ёб*ный'),('блядь','бл*дь'),('нахуй','на*уй'),('эротик','эр*тик'),('похоть','п*хоть')]:
        text = re.sub(pattern,sub,text,flags=re.I)
    return text

phrases=[]
chunk=[]
for i,w in enumerate(words):
    if not w['text']:continue
    chunk.append(dict(text=censor(w['text']),from_=round(w['startMs']/1000,3),to=round(w['endMs']/1000,3)))
    nxt=words[i+1]['startMs']/1000 if i+1<len(words) else w['endMs']/1000+.12
    end=bool(re.search(r'[.!?…]$',w['text']))
    if len(chunk)>=4 or end or nxt-w['endMs']/1000>.35:
        for item in chunk:item['from']=item.pop('from_')
        phrases.append(dict(from_=chunk[0]['from'],to=round(min(nxt,chunk[-1]['to']+.2),3),words=chunk));chunk=[]
if chunk:
    for item in chunk:item['from']=item.pop('from_')
    phrases.append(dict(from_=chunk[0]['from'],to=chunk[-1]['to'],words=chunk))
for ph in phrases:ph['from']=ph.pop('from_')

def norm(s):return re.sub(r'[^\wё-]','',s.lower())
def locate(phrase,default):
    wanted=[norm(t) for t in phrase.split()];hay=[norm(w['text']) for w in words]
    for i in range(len(hay)-len(wanted)+1):
        if hay[i:i+len(wanted)]==wanted:return words[i]['startMs']/1000
    return default

accents=[dict(from_=0,to=3.15,text='Соблазняют лентой',top=.16)]
for query,label,default in [('шорт-драмы','Шорт-драмы',5),('не хочу это видеть','Не хочу это видеть',10),('детям','Может попасть детям',45),('без своей воли','Без своей воли',60),('Пожалуйста уберите','Пожалуйста, уберите',75),('уводит от цели','Уводит от цели',96),('24/7','24/7',115),('Что думаете','Что думаете?',119)]:
    at=locate(query,default);accents.append(dict(from_=round(at,3),to=round(at+2.2,3),text=label))
for a in accents:a['from']=a.pop('from_')
# Убрать субтитру, дублирующую акцент (правила 0109): когда акцент показывает те же слова, подпись молчит
def _anorm(s): return re.sub(r'[^\wё]','',s.lower())
phrases = [p for p in phrases if not any(
    _anorm(' '.join(w['text'] for w in p['words'])) == _anorm(a['text'])
    and a['from'] <= p['from'] < a['from'] + 1.5
    for a in accents)]
length=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(d/'source.mp4')]))
for ph in phrases:ph['to']=min(length,ph['to'])
for a in accents:a['to']=min(length,a['to'])
recipe=json.loads((KNOWLEDGE/'recipes/yudzhisi-ultra.json').read_text())
plan=dict(video='etot/ultra-lenta-02/base.mp4',duration=round(length,3),capMode='ultra',capY=.68,smallSize=42,inserts=[],stickers=[],captions=[{'from':p['from'],'to':p['to'],'small':'','big':' '.join(w['text'] for w in p['words']),'key':False} for p in phrases],ultra=dict(phrases=phrases,accents=accents,color=recipe.get('typography',{}).get('accent',{}).get('color','#E8E4AD')),)
shutil.copy2(d/'source.mp4',pub/'base.mp4')
for target,data in [(d/'plan.json',plan),(video_dir/'TEXT-PLAN-V2.json',plan),(d/'props-text-v2.json',{'plan':plan}),(d/'words.text-v2.json',words)]:target.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
# Даша отменила старый подбор стоков; история ответов остаётся в резервной копии.
(d/'inserts.plan.json').write_text(json.dumps({'video':'video:dadaria-reels/ultra-lenta','items':[],'cancelled_by_user':'Вставки мои, проще сама их добавлю. Последняя правка ev-20261114-153625-0f36.','previous':'inserts.plan.before-text-v2.json'},ensure_ascii=False,indent=1)+'\n')
montage=json.loads((d/'montage.before-text-v2.json').read_text())
montage.update(stickers=[],inserts={},ins_extra=[],title=None,outro=None,cap_mode='ultra',capY=.68,cap_font='inter',no_lists=True,music=None)
(d/'montage.json').write_text(json.dumps(montage,ensure_ascii=False,indent=1)+'\n')
print(f'{length:.2f} s; {len(phrases)} phrases; {len(accents)} accents; no inserts')
