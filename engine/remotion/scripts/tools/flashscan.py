"""Проверка готового ролика на мигание: ищет короткие (1–4 кадра) участки «бумажного» фона между вставками.
Запуск: .venv/bin/python scripts/tools/flashscan.py <готовый.mp4>; печатает подозрительные отрезки (см. knowledge/rules/checklist.md)."""
import sys, subprocess, numpy as np
src=sys.argv[1]; w,h=54,96; fps=10
p=subprocess.run(["ffmpeg","-v","error","-i",src,"-vf",f"fps={fps},scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
fr=np.frombuffer(p,np.uint8).reshape(-1,h,w,3).astype(int)
paper=np.array([0xCF,0xCB,0xC1])
# бумага: левый верхний и правый нижний углы близки к цвету бумаги
corner=np.concatenate([fr[:,2:8,1:5].reshape(len(fr),-1,3),fr[:,-8:-2,-5:-1].reshape(len(fr),-1,3)],1)
isp=(np.abs(corner-paper).sum(2).mean(1)<40)
runs=[];cur=isp[0];st=0
for i,v in enumerate(list(isp)+[not isp[-1]]):
    if v!=cur: runs.append((cur,st/fps,i/fps)); cur=v; st=i
for i,(v,a,b) in enumerate(runs):
    if not v and 0<i<len(runs)-1 and b-a<1.5: print(f"говорящий {a:.1f}-{b:.1f} ({b-a:.1f} с)")
