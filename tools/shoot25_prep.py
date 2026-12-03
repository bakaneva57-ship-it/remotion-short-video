# Партия 25.11: склейка дублей темы в topic-N.mp4 + montage.json (дефолт dadaria-reels + serif-center). По образцу shoot24_prep.py.
import json,subprocess,sys,os
sys.path.insert(0,'engine/remotion/scripts'); import paths
S='projects/dadaria-reels/media/2026-11-25-исходники'; CI='projects/dadaria-reels/media/clip-inserts'
D=json.load(open('knowledge/styles/defaults/dadaria-reels.json'))
for t in json.load(open(f'{S}/topics.json')):
    if sys.argv[1:] and str(t['n']) not in sys.argv[1:]: continue
    out=f'{S}/topic-{t["n"]:02d}.mp4'; lst=f'{S}/topic-{t["n"]:02d}.txt'
    open(lst,'w').write(''.join(f"file '{os.path.abspath(S)}/IMG_{k}.MOV'\n" for k in t['takes']))
    if not os.path.exists(out):
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',lst,'-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30','-c:v','libx264','-crf','20','-preset','veryfast','-af','pan=mono|c0=c0+c1','-ac','2','-c:a','aac','-ar','48000',out],check=True)
    d=f'{CI}/shoot-25-11-t{t["n"]}/01'; os.makedirs(d,exist_ok=True)
    m=dict(D); m.update(title=t['title'],title_style='serif',source=out,stickers=[],inserts=[],ins_extra=[],music=D.get('music'))
    W=[];off=0
    for k in t['takes']:
        for w in json.load(open(f'{S}/words/IMG_{k}.json')):
            w=dict(w)
            for f in ('startMs','endMs','timestampMs','speechEndMs'):
                if f in w: w[f]+=off
            W.append(w)
        off+=int(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{S}/IMG_{k}.MOV']))*1000)
    json.dump(W,open(f'{d}/words.json','w'),ensure_ascii=False)
    import shutil; B=os.path.join(str(paths.RENDERS),'ЧЕРНОВИКИ','нарезка',f'нарезка-shoot-25-11-t{t["n"]}-01-вариант-Б-без-пауз.mp4')
    shutil.copy2(out,B); shutil.rmtree(f'{d}/v1',ignore_errors=True)
    json.dump(m,open(f'{d}/montage.json','w'),ensure_ascii=False,indent=1); print('ok',t['n'],out)
