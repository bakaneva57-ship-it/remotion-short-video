# Flipnote v5 (все слова её текста lyrics-her.txt, синхрон по ASR+онсетам, постоянное движение; на базе v4)
# v4: (30 с со строки «Скучаю не по попсу», 10.6 с трека; слова из track-lyrics-ru.json вручную почищены). База v3: кадры по тексту трека (Too Slow, 2.2-10.0 с трека), крутая героиня: погоня, пушка, аллигаторы, тигр, авария. Python+numpy+PIL+ffmpeg
import numpy as np, wave, subprocess, math, random, os, json
from PIL import Image, ImageDraw, ImageFont, ImageChops
HERE=os.path.dirname(os.path.abspath(__file__))
WAV="/Users/darabakaneva/Desktop/DASH BASH - TO SLOW d1.wav"
OUT=os.path.expanduser("~/Movies/Ролики/ЧЕРНОВИКИ/flipnote-test-v5.mp4")
T0=10.6; DUR=30.0; FPS=30; W,H=540,960
TMP="/private/tmp/claude-501/-Users-darabakaneva-content-factory/57ed2ef2-b2c8-41f7-b840-47af3ffb1bd6/scratchpad/fl5"
os.makedirs(TMP,exist_ok=True)
subprocess.run(["ffmpeg","-y","-v","error","-ss",str(T0),"-t",str(DUR),"-i",WAV,"-ac","1","-ar","22050",TMP+"/s.wav"],check=True)
w=wave.open(TMP+"/s.wav"); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); sr=w.getframerate()
n=512; fr=[np.abs(np.fft.rfft(x[i:i+1024]*np.hanning(1024))) for i in range(0,len(x)-1024,n)]
fl=np.array([np.maximum(fr[i]-fr[i-1],0).sum() for i in range(1,len(fr))]); fl/=fl.max()
tt=(np.arange(1,len(fr))*n+512)/sr
beat_all=[tt[i] for i in range(len(fl)) if fl[i]>0.35 and (i==0 or fl[i]>=fl[i-1]) and (i==len(fl)-1 or fl[i]>=fl[i+1])]
# слова: КАЖДОЕ слово её текста (lyrics-her.txt), время = начало слова в track-lyrics-ru.json (нечёткое выравнивание по порядку),
# пропуски распознавания распределены между соседями, начала уточнены онсетами вокальной полосы
import re,difflib
def build_words():
    txt=open(HERE+"/lyrics-her.txt").read().replace("——","").replace("(","").replace(")","")
    A=re.findall(r"[A-Za-zА-Яа-яЁё’']+",txt)
    rec=[(q["text"].strip(" .,").lower(),q["startMs"]/1000) for q in json.load(open(HERE+"/track-lyrics-ru.json")) if T0-0.2<=q["startMs"]/1000<T0+DUR+0.5]
    nz=lambda q:q.lower().replace("ё","е")
    sim=lambda p,q:difflib.SequenceMatcher(None,nz(p),nz(q)).ratio()
    N,M=len(A),len(rec); S=np.zeros((N+1,M+1)); P=np.zeros((N+1,M+1),int); gap=-0.3
    S[:,0]=np.arange(N+1)*gap; S[0,:]=np.arange(M+1)*gap
    for i in range(1,N+1):
        for j in range(1,M+1):
            q=sim(A[i-1],rec[j-1][0]); q=(q-0.45)*2 if q>0.5 else -1
            c=[S[i-1,j-1]+q,S[i-1,j]+gap,S[i,j-1]+gap]; k=int(np.argmax(c)); S[i,j]=c[k]; P[i,j]=k
    i,j=N,M; m={}
    while i>0 and j>0:
        k=P[i,j]
        if k==0:
            if sim(A[i-1],rec[j-1][0])>0.5: m[i-1]=rec[j-1][1]
            i-=1; j-=1
        elif k==1: i-=1
        else: j-=1
    ts=[m.get(i) for i in range(N)]
    known=[i for i in range(N) if ts[i] is not None]
    for a_,b_ in zip(known,known[1:]):   # пропуски: между соседями
        k=b_-a_-1
        if k:
            s0=ts[a_]+min(0.4,(ts[b_]-ts[a_])/(k+1)); e0=ts[b_]-0.1
            for q in range(k): ts[a_+1+q]=s0+(e0-s0)*q/max(k,1) if k>1 else (ts[b_]-0.3 if ts[b_]-ts[a_]>0.8 else (ts[a_]+ts[b_])/2)
    # конец окна: после последнего известного слова добавить не нужно (текст кончается «Его стиль как»)
    return A,ts,m
A_,TS_,MATCH_=build_words()
# онсеты вокальной полосы (300-3500 Гц), шаг 128
_h=128; _fr=[np.abs(np.fft.rfft(x[i:i+1024]*np.hanning(1024)))[14:165] for i in range(0,len(x)-1024,_h)]
_fx=np.array([0]+[np.maximum(np.log1p(_fr[i])-np.log1p(_fr[i-1]),0).sum() for i in range(1,len(_fr))]); _fx/=_fx.max()
_tx=(np.arange(len(_fr))*_h+512)/sr   # время в клипе
def snap(t):
    best=None
    for i in range(len(_fx)):
        if abs(_tx[i]-t)<=0.08 and _fx[i]>0.22 and (best is None or _fx[i]>_fx[best]): best=i
    return _tx[best] if best is not None else t
WORDS=[]; _last=-1
for wd,tt_ in zip(A_,TS_):
    t_=snap(tt_-T0) if tt_ is not None else tt_
    if t_ is None: continue
    t_=max(t_,_last+0.1); _last=t_
    if 0<=t_<DUR-0.15: WORDS.append((t_,wd))
PINK=(255,170,200);YEL=(255,230,110);MINT=(150,225,190);GRN=(90,200,90)
BLK=(20,20,20)
f1="/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
f2="/System/Library/Fonts/MarkerFelt.ttc"
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.0
def dither(mask,color,dens,bg=(255,255,255)):
    # mask: PIL L. dens 0..1 -> ordered dots
    m=np.array(mask)>0; yy,xx=np.indices(m.shape)
    on=(B[yy%4,xx%4]<dens)&m
    a=np.zeros((*m.shape,4),np.uint8); a[on]=(*color,255)
    return Image.fromarray(a,"RGBA")
def jit(pts,rng,a=1.6):
    return [(p[0]+rng.uniform(-a,a),p[1]+rng.uniform(-a,a)) for p in pts]
def line(d,pts,rng,wd=3,a=1.5):
    # плотная ломаная с дрожью
    out=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        k=max(2,int(math.hypot(x1-x0,y1-y0)/14))
        for i in range(k): out.append((x0+(x1-x0)*i/k,y0+(y1-y0)*i/k))
    out.append(pts[-1]); d.line(jit(out,rng,a),fill=BLK,width=wd,joint="curve")
def circ(cx,cy,r,rng,k=24,a=1.5):
    return [(cx+math.cos(2*math.pi*i/k)*r*(1+rng.uniform(-.015,.015)),cy+math.sin(2*math.pi*i/k)*r) for i in range(k+1)]
f1="/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
f2="/System/Library/Fonts/MarkerFelt.ttc"
RED=(255,110,110)
def poly(d,pts,rng,wd=3,a=1.3):
    line(d,pts+[pts[0]],rng,wd,a)
def fillm(img,pts_fn,color,dens):
    m=Image.new("L",(W,H),0); pts_fn(ImageDraw.Draw(m)); img.alpha_composite(dither(m,color,dens)); return m
def head(img,hx,hy,r,rng,boil,beat,shades=True,mouth="smirk",hair_len=True):
    d=ImageDraw.Draw(img); s=r/110
    if hair_len:
        hair=Image.new("L",(W,H),0); hd=ImageDraw.Draw(hair)
        hd.ellipse((hx-r*1.02,hy-r*1.02,hx+r*1.02,hy+r*1.02),fill=255)
        hd.polygon([(hx-r*1.02,hy),(hx+r*1.02,hy),(hx+r*1.15,hy+r*2.2),(hx-r*1.15,hy+r*2.2)],fill=255)
        img.alpha_composite(dither(hair,(70,70,70),0.14))
    d.ellipse((hx-r,hy-r,hx+r,hy+r),fill=(255,255,255))
    face=Image.new("L",(W,H),0); ImageDraw.Draw(face).ellipse((hx-r*.98,hy-r*.98,hx+r*.98,hy+r*.98),fill=255)
    ch=Image.new("L",(W,H),0); c=ImageDraw.Draw(ch)
    c.ellipse((hx-77*s,hy+25*s,hx-32*s,hy+58*s),fill=255); c.ellipse((hx+32*s,hy+25*s,hx+77*s,hy+58*s),fill=255)
    img.alpha_composite(dither(ch,PINK,0.85))
    line(d,circ(hx,hy,r,rng),rng,3,1.8)
    b2=Image.new("L",(W,H),0); bb=ImageDraw.Draw(b2)
    bb.pieslice((hx-r*1.04,hy-r*1.04,hx+r*1.04,hy+r*1.04),180,360,fill=255)
    bb.polygon([(hx-r*1.04,hy-58*s),(hx-70*s,hy-10*s),(hx-30*s,hy-50*s),(hx+10*s,hy-5*s),(hx+50*s,hy-50*s),(hx+r*1.04,hy-30*s),(hx+r*1.04,hy-r*1.04),(hx-r*1.04,hy-r*1.04)],fill=255)
    img.alpha_composite(dither(ImageChops.multiply(b2,face),(60,60,60),0.28))
    line(d,[(hx-r*1.02,hy-45*s),(hx-70*s,hy-10*s),(hx-30*s,hy-50*s),(hx+10*s,hy-5*s),(hx+50*s,hy-50*s),(hx+r,hy-28*s)],rng,3)
    if hair_len:
        line(d,[(hx-r*1.02,hy-10*s),(hx-r*1.14,hy+r*2.2)],rng,3); line(d,[(hx+r*1.02,hy-10*s),(hx+r*1.14,hy+r*2.2)],rng,3)
    for ex in(-38,38):
        if shades:
            d.rounded_rectangle((hx+ex*s-26*s,hy-2*s,hx+ex*s+26*s,hy+28*s),radius=int(8*s),fill=BLK)
            d.line((hx+ex*s-22*s,hy+2*s,hx+ex*s-8*s,hy+2*s),fill=(255,255,255),width=2)
        else: d.ellipse((hx+ex*s-9*s,hy+2*s,hx+ex*s+9*s,hy+26*s),fill=BLK)
    if shades: line(d,[(hx-12*s,hy+10*s),(hx+12*s,hy+10*s)],rng,3)
    if mouth=="open": d.ellipse((hx-16*s,hy+52*s,hx+16*s,hy+84*s),outline=BLK,fill=(255,120,150),width=3)
    else: line(d,[(hx-20*s,hy+66*s),(hx-4*s,hy+72*s),(hx+22*s,hy+56*s)],rng,3)
def gun(img,cx,cy,ang,rng,sc=1.0):
    d=ImageDraw.Draw(img); ca,sa=math.cos(ang),math.sin(ang)
    def P(u,v): return (cx+(u*ca-v*sa)*sc,cy+(u*sa+v*ca)*sc)
    body=[P(0,-14),P(95,-14),P(95,6),P(40,6),P(32,48),P(8,48),P(14,6),P(0,6)]
    fillm(img,lambda dd: dd.polygon(body,fill=255),(120,120,140),0.8)
    poly(d,body,rng,3)
def flash(img,x,y,r,rng):
    d=ImageDraw.Draw(img); pts=[]
    for i in range(16):
        a=i*math.pi/8; rr=r*(1 if i%2==0 else .45)*rng.uniform(.85,1.1); pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    d.polygon(pts,fill=YEL); line(d,pts+[pts[0]],rng,3,2)
def car(img,cx,cy,sc,rng,t,boil,beat,rocket=False,tilt=0.0,girl_in=True):
    # розовая дорогая тачка сбоку (едет вправо)
    d=ImageDraw.Draw(img)
    def P(u,v):
        ca,sa=math.cos(tilt),math.sin(tilt); return (cx+(u*ca-v*sa)*sc,cy+(u*sa+v*ca)*sc)
    body=[P(-200,0),P(-190,-45),P(-90,-55),P(-40,-105),P(70,-105),P(125,-55),P(205,-45),P(215,0),P(190,22),P(-190,22)]
    fillm(img,lambda dd: dd.polygon(body,fill=255),PINK,0.8)
    fillm(img,lambda dd: dd.polygon([P(-200,0),P(215,0),P(190,22),P(-190,22)],fill=255),(255,120,170),0.3)
    poly(d,body,rng,4)
    win=[P(-30,-95),P(-60,-55),P(115,-55),P(65,-95)]
    fillm(img,lambda dd: dd.polygon(win,fill=255),(190,225,245),0.6); poly(d,win,rng,3)
    if girl_in:
        hx,hy=P(20,-72); head(img,hx,hy,22*sc,rng,boil,beat,True,"smirk",False)
    line(d,[P(-190,-12),P(200,-12)],rng,2)
    for u in(-120,125):
        wx,wy=P(u,22); r=40*sc
        d.ellipse((wx-r,wy-r,wx+r,wy+r),fill=(255,255,255)); fillm(img,lambda dd: dd.ellipse((wx-r,wy-r,wx+r,wy+r),fill=255),(60,60,60),0.55)
        line(d,circ(wx,wy,r,rng,16),rng,4,1.2); a0=t*14
        for k in range(4): line(d,[(wx,wy),(wx+math.cos(a0+k*1.57)*r*.85,wy+math.sin(a0+k*1.57)*r*.85)],rng,2,1)
    if rocket:
        fx,fy=P(-205,-20); L=(120+beat*80)*sc
        fl_=[(fx,fy-24*sc),(fx-L,fy-6*sc),(fx-L*.55,fy),(fx-L*1.1,fy+10*sc),(fx,fy+24*sc)]
        fillm(img,lambda dd: dd.polygon(fl_,fill=255),YEL,0.9); fillm(img,lambda dd: dd.polygon([(fx,fy-12*sc),(fx-L*.6,fy),(fx,fy+12*sc)],fill=255),RED,0.7)
        poly(d,fl_,rng,3)
def tiger(img,cx,cy,sc,rng,t):
    d=ImageDraw.Draw(img); ph=math.sin(t*16)*22*sc
    def P(u,v): return (cx+u*sc,cy+v*sc)
    body=[P(-110,-30),P(-60,-60),P(60,-60),P(110,-30),P(105,25),P(-105,25)]
    fillm(img,lambda dd: dd.polygon(body,fill=255),(255,170,90),0.8); poly(d,body,rng,4)
    for u in range(-80,90,36): line(d,[P(u,-58),P(u+10,-20)],rng,5,1)
    for u,s in((-85,1),(-35,-1),(55,1),(95,-1)):
        line(d,[P(u,22),(cx+u*sc+s*ph,cy+85*sc)],rng,4)
    hx,hy=P(130,-45); r=42*sc
    d.ellipse((hx-r,hy-r,hx+r,hy+r),fill=(255,255,255)); fillm(img,lambda dd: dd.ellipse((hx-r,hy-r,hx+r,hy+r),fill=255),(255,170,90),0.8)
    line(d,circ(hx,hy,r,rng,18),rng,4,1.2)
    for s in(-1,1): d.polygon([(hx+s*r*.6,hy-r*.8),(hx+s*r*.95,hy-r*1.4),(hx+s*r*.2,hy-r)],outline=BLK,fill=(255,170,90))
    d.ellipse((hx-14*sc,hy-10*sc,hx-4*sc,hy),fill=BLK); d.ellipse((hx+10*sc,hy-10*sc,hx+20*sc,hy),fill=BLK)
    d.polygon([(hx-22*sc,hy+12*sc),(hx+30*sc,hy+12*sc),(hx+4*sc,hy+36*sc)],fill=(255,255,255),outline=BLK)
    for u in(-8,8): d.polygon([(hx+u*sc,hy+14*sc),(hx+(u+6)*sc,hy+14*sc),(hx+(u+3)*sc,hy+28*sc)],fill=(255,255,255),outline=BLK)
    line(d,[P(-105,-20),P(-165,-70),P(-150,-110)],rng,5)
def gator(img,cx,cy,sc,rng,t,flip=1):
    d=ImageDraw.Draw(img); op=(0.5+0.5*math.sin(t*12))*28*sc
    def P(u,v): return (cx+u*sc*flip,cy+v*sc)
    body=[P(-130,-14),P(-60,-30),P(40,-26),P(100,-18),P(100,16),P(-130,16)]
    fillm(img,lambda dd: dd.polygon(body,fill=255),MINT,0.85); poly(d,body,rng,4)
    for u in range(-110,90,30): d.polygon([P(u,-14),P(u+10,-34),P(u+20,-14)],fill=MINT,outline=BLK)
    up=[P(100,-18),P(210,-14-op*.2),P(210,0-op*.2),P(100,0)]; lo=[P(100,2),P(205,6+op),P(205,18+op),P(100,18)]
    for pp in(lo,up): fillm(img,lambda dd: dd.polygon(pp,fill=255),MINT,0.85); poly(d,pp,rng,4)
    for u in range(120,205,16):
        d.polygon([P(u,0-op*.2),P(u+6,10),P(u+12,0-op*.2)],fill=(255,255,255),outline=BLK)
    ex,ey=P(110,-24); d.ellipse((ex-9,ey-9,ex+9,ey+9),fill=(255,255,255),outline=BLK,width=3); d.ellipse((ex-3,ey-3,ex+3,ey+3),fill=BLK)
def road(img,t,speed,rng,y=640):
    d=ImageDraw.Draw(img)
    fillm(img,lambda dd: dd.rectangle((0,y,W,H),fill=255),(150,150,160),0.3)
    line(d,[(0,y),(W,y)],rng,4,1.5)
    off=(t*speed)%110
    for xx in range(-120,W+120,110): line(d,[(xx-off,y+120),(xx-off+55,y+120)],rng,6,1)
def speedlines(img,t,rng,n=9,ymin=180,ymax=620):
    d=ImageDraw.Draw(img)
    for i in range(n):
        r=random.Random(i*31+int(t*10)); y=r.randint(ymin,ymax); x=r.randint(0,W); L=r.randint(90,240)
        line(d,[(x,y),(x+L,y)],rng,3,1)
def boom(img,cx,cy,r,rng,ph):
    d=ImageDraw.Draw(img); pts=[]
    for i in range(24):
        a=i*math.pi/12; rr=r*(1 if i%2==0 else .62)*rng.uniform(.9,1.08); pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr))
    fillm(img,lambda dd: dd.polygon(pts,fill=255),YEL,0.95)
    pts2=[(cx+(px-cx)*.6,cy+(py-cy)*.6) for px,py in pts]
    fillm(img,lambda dd: dd.polygon(pts2,fill=255),RED,0.85)
    line(d,pts+[pts[0]],rng,4,2)
def stars(img,boil,beat):
    rng=random.Random(boil*13); d=ImageDraw.Draw(img)
    for i in range(5):
        r=random.Random(i*99); x=r.randint(40,500); y=r.randint(40,900)
        s=8+int(beat*6)
        if abs(x-270)<150 and 150<y<800: continue
        c=[PINK,YEL,MINT][i%3]
        pts=[(x,y-s*2),(x+s*.6,y-s*.6),(x+s*2,y),(x+s*.6,y+s*.6),(x,y+s*2),(x-s*.6,y+s*.6),(x-s*2,y),(x-s*.6,y-s*.6),(x,y-s*2)]
        d.polygon(pts,fill=c); line(d,pts,rng,2,1)
def cam(img,zoom,cxp,cyp,sh,rng,tb=0.0):
    # постоянное движение камеры: дыхание зума + дрейф + удар-наезд раз в 1.4 с (как наезды на леденец в рефе); слова остаются в безопасной зоне
    ph=(tb%1.4)/1.4; punch=0.07*ease(ph*1.6) if ph<0.625 else 0.07*(1-ease((ph-0.625)/0.375))*0
    zoom=min(max(zoom,1.0)*(1.03+punch)+0.02*math.sin(tb*2.3),1.15); cw,ch=W/zoom,H/zoom
    cxp+=26*math.sin(tb*1.7); cyp+=18*math.sin(tb*1.3+1)
    x0=cxp-cw/2+rng.uniform(-sh,sh); y0=cyp-ch/2+rng.uniform(-sh,sh)
    x0=min(max(x0,0),min(W-cw,25)); y0=min(max(y0,max(0,640-720/zoom)),min(H-ch,290-165/zoom))
    return img.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((W,H),Image.NEAREST)
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
PLACED=[]
def burst_text(img,txt,cx,cy,fs,rng,col,rot=0,age=1):
    # пухлый вылетающий текст
    tmp=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(tmp); font=ImageFont.truetype(f2,fs)
    tw=d.textlength(txt,font=font)
    while tw+fs/3>W-230 and fs>30:  # длинное слово не вылезает за край (её мульт 19.11, «МУРАШКИ»)
        fs=int(fs*.9); font=ImageFont.truetype(f2,fs); tw=d.textlength(txt,font=font)
    cy=max(290+fs/2,min(cy,640-fs/2)); cx=max(100+tw/2+fs/10,min(cx,W-135-tw/2))  # с запасом на наезд камеры (Проверяющий 19.11)
    for _ in range(6):  # не ставить слово на слово
        hit=[b for b in PLACED if abs(b[1]-cy)<(b[2]+fs)/2*1.15 and abs(b[0]-cx)<(b[3]+tw)/2]
        if not hit: break
        cy=min(640-fs/2,max(b[1] for b in hit)+(max(b[2] for b in hit)+fs)/2*1.2)
    PLACED.append((cx,cy,fs,tw))  # безопасная зона Reels с запасом на наезд камеры
    x=cx-tw/2; y=cy-fs/2
    d.text((x,y),txt,font=font,fill=(255,255,255),stroke_width=int(fs/6),stroke_fill=BLK)
    d.text((x,y),txt,font=font,fill=(255,255,255),stroke_width=int(fs/12),stroke_fill=(255,255,255))
    d.text((x,y),txt,font=font,fill=col)
    if rot: tmp=tmp.rotate(rot,center=(cx,cy),resample=Image.BICUBIC)
    img.alpha_composite(tmp)
def small_text(img,txt,x,y,rng,fs=64):
    d=ImageDraw.Draw(img); font=ImageFont.truetype(f1,fs)
    x+=rng.uniform(-2,2); y+=rng.uniform(-2,2); tw=d.textlength(txt,font=font)
    y=max(175,min(y,690-fs)); x=max(70,min(x,W-100-tw)); d.text((x,y),txt,font=font,fill=BLK,stroke_width=1)
    line(d,[(x,y+fs+8),(x+tw*.5,y+fs+14),(x+tw,y+fs+7)],rng,3,2)# ---- новые образы v4 ----
def poster(img,cx,cy,sc,rng,crossed=True):
    d=ImageDraw.Draw(img); r=(cx-90*sc,cy-130*sc,cx+90*sc,cy+130*sc)
    fillm(img,lambda dd: dd.rectangle(r,fill=255),PINK,0.7); d.rectangle(r,outline=BLK,width=4)
    d.ellipse((cx-40*sc,cy-90*sc,cx+40*sc,cy-10*sc),fill=(255,255,255),outline=BLK,width=3)
    for u in(-14,14): d.ellipse((cx+u*sc-4,cy-56*sc,cx+u*sc+4,cy-46*sc),fill=BLK)
    d.arc((cx-18*sc,cy-42*sc,cx+18*sc,cy-22*sc),0,180,fill=BLK,width=3)
    d.text((cx-60*sc,cy+30*sc),"POP",font=ImageFont.truetype(f2,int(70*sc)),fill=BLK)
    if crossed:
        line(d,[(r[0]-30,r[1]-20),(r[2]+30,r[3]+20)],rng,10,3); line(d,[(r[2]+30,r[1]-20),(r[0]-30,r[3]+20)],rng,10,3)
def books(img,cx,cy,n,rng,sc=1.0):
    d=ImageDraw.Draw(img)
    for k in range(n):
        w_=(200-k%3*30)*sc; y=cy-k*38*sc; x=cx+((k*53)%40-20)*sc
        rr=(x-w_/2,y-34*sc,x+w_/2,y)
        fillm(img,lambda dd: dd.rectangle(rr,fill=255),[YEL,MINT,PINK][k%3],0.8); d.rectangle(rr,outline=BLK,width=3)
def mask(img,cx,cy,sc,rng,happy=True):
    d=ImageDraw.Draw(img); r=(cx-70*sc,cy-90*sc,cx+70*sc,cy+90*sc)
    fillm(img,lambda dd: dd.ellipse(r,fill=255),YEL if happy else MINT,0.85); d.ellipse(r,outline=BLK,width=4)
    for u in(-28,28): d.ellipse((cx+u*sc-12*sc,cy-35*sc,cx+u*sc+12*sc,cy-5*sc),fill=BLK)
    if happy: d.arc((cx-40*sc,cy,cx+40*sc,cy+60*sc),0,180,fill=BLK,width=5)
    else: d.arc((cx-40*sc,cy+30*sc,cx+40*sc,cy+90*sc),180,360,fill=BLK,width=5)
def crown(img,cx,cy,sc,rng):
    d=ImageDraw.Draw(img); p=[(cx-80*sc,cy),(cx-90*sc,cy-90*sc),(cx-40*sc,cy-40*sc),(cx,cy-110*sc),(cx+40*sc,cy-40*sc),(cx+90*sc,cy-90*sc),(cx+80*sc,cy)]
    fillm(img,lambda dd: dd.polygon(p,fill=255),YEL,0.95); poly(d,p,rng,4)
def note(img,x,y,s,rng,col=PINK):
    d=ImageDraw.Draw(img); d.ellipse((x-s*.5,y-s*.35,x+s*.5,y+s*.35),fill=col,outline=BLK,width=3)
    line(d,[(x+s*.5,y),(x+s*.5,y-s*2)],rng,4,1); line(d,[(x+s*.5,y-s*2),(x+s*1.3,y-s*1.5)],rng,4,1)
def tag(img,cx,cy,sc,rng,txt="$$$"):
    d=ImageDraw.Draw(img); p=[(cx-80*sc,cy-50*sc),(cx+50*sc,cy-50*sc),(cx+100*sc,cy),(cx+50*sc,cy+50*sc),(cx-80*sc,cy+50*sc)]
    fillm(img,lambda dd: dd.polygon(p,fill=255),YEL,0.9); poly(d,p,rng,4)
    d.ellipse((cx+55*sc,cy-8*sc,cx+71*sc,cy+8*sc),fill=(255,255,255),outline=BLK,width=3)
    d.text((cx-60*sc,cy-34*sc),txt,font=ImageFont.truetype(f2,int(60*sc)),fill=BLK)
def gem(img,cx,cy,sc,rng):
    d=ImageDraw.Draw(img); p=[(cx-70*sc,cy-30*sc),(cx-35*sc,cy-70*sc),(cx+35*sc,cy-70*sc),(cx+70*sc,cy-30*sc),(cx,cy+70*sc)]
    fillm(img,lambda dd: dd.polygon(p,fill=255),(160,220,255),0.85); poly(d,p,rng,4)
    line(d,[(cx-70*sc,cy-30*sc),(cx+70*sc,cy-30*sc)],rng,3,1); line(d,[(cx-35*sc,cy-70*sc),(cx-15*sc,cy-30*sc),(cx,cy+70*sc)],rng,3,1)
def bag(img,cx,cy,sc,rng,col):
    d=ImageDraw.Draw(img); p=[(cx-50*sc,cy-60*sc),(cx+50*sc,cy-60*sc),(cx+60*sc,cy+60*sc),(cx-60*sc,cy+60*sc)]
    fillm(img,lambda dd: dd.polygon(p,fill=255),col,0.85); poly(d,p,rng,4)
    d.arc((cx-25*sc,cy-100*sc,cx+25*sc,cy-30*sc),180,360,fill=BLK,width=4)
def coin(img,x,y,r,rng):
    d=ImageDraw.Draw(img); d.ellipse((x-r,y-r,x+r,y+r),fill=YEL,outline=BLK,width=3); d.text((x-r*.35,y-r*.7),"$",font=ImageFont.truetype(f2,int(r*1.4)),fill=BLK)
def robot(img,cx,cy,sc,rng,beat):
    d=ImageDraw.Draw(img)
    for (a,b,c,e,col) in [(-70,40,70,160,(180,190,210)),(-85,-100,85,40,(200,210,230))]:
        rr=(cx+a*sc,cy+b*sc,cx+c*sc,cy+e*sc); fillm(img,lambda dd: dd.rectangle(rr,fill=255),col,0.8); d.rectangle(rr,outline=BLK,width=4)
    line(d,[(cx,cy-100*sc),(cx,cy-150*sc)],rng,4,1); d.ellipse((cx-12*sc,cy-170*sc,cx+12*sc,cy-146*sc),fill=RED if beat>.3 else YEL,outline=BLK,width=3)
    for u in(-40,40): d.ellipse((cx+u*sc-18*sc,cy-60*sc,cx+u*sc+18*sc,cy-24*sc),fill=MINT,outline=BLK,width=3); d.ellipse((cx+u*sc-5*sc,cy-48*sc,cx+u*sc+5*sc,cy-36*sc),fill=BLK)
    for k in range(5): line(d,[(cx-50*sc+k*25*sc,cy-5*sc),(cx-50*sc+k*25*sc,cy+15*sc)],rng,3,1)
    d.text((cx-52*sc,cy+60*sc),"GPT",font=ImageFont.truetype(f2,int(46*sc)),fill=BLK)
    for s in(-1,1): line(d,[(cx+s*85*sc,cy+60*sc),(cx+s*140*sc,cy+120*sc+math.sin(beat*6)*10*sc)],rng,5,1)
# сцены (время клипа): (старт, конец)
PLAN=[(0,3.0),(3.0,5.5),(5.5,8.5),(8.5,14.2),(14.2,18.9),(18.9,22.4),(22.4,26.9),(26.9,30.0)]
def scene_of(t):
    for i,(a,b) in enumerate(PLAN):
        if a<=t<b: return i,a,b
    return len(PLAN)-1,PLAN[-1][0],PLAN[-1][1]
def drift(img,tb,rng):
    # вечно плывущие мелкие фигурки на фоне (движение не стоит ни кадра)
    d=ImageDraw.Draw(img)
    for k in range(7):
        r=random.Random(k*41); x=(r.randint(0,W)+tb*(50+r.randint(0,60)))%(W+80)-40; y=(r.randint(120,820)+math.sin(tb*2+k)*40)
        sz=8+r.randint(0,7); c=[PINK,YEL,MINT][k%3]
        if k%2: d.ellipse((x-sz,y-sz,x+sz,y+sz),fill=c,outline=BLK,width=2)
        else: d.polygon([(x,y-sz),(x+sz,y+sz),(x-sz,y+sz)],fill=c,outline=BLK)
COLS=[YEL,PINK,MINT]
def draw_words(img,t,rng):
    # все слова её текста: каждое появляется в кадре t>=время слова (задержка <=1 кадра), живёт до прихода слова через одно (но не дольше 1.5 с), два слота
    PLACED.clear(); vis=[(k,wt,wd) for k,(wt,wd) in enumerate(WORDS) if wt<=t+1e-6]
    show=[v for v in vis if t-v[1]<1.5][-2:]
    for k,wt,wd in show:
        age=t-wt; sc=1+max(0,.3-age)*1.2
        slot=k%2; cy=[320,590][slot]+math.sin(t*3+k)*10; cx=270+(-1 if slot==0 else 1)*50+math.cos(t*2.2+k)*12
        burst_text(img,wd,cx,cy,int(96*sc),rng,COLS[k%3],[-5,4,-3][k%3]+math.sin(t*4+k)*2)
def draw_frame(f):
    t=f/FPS; boil=f//3; tb=boil*3/FPS
    beat=0.0
    for b in beat_all:
        dt=tb-b
        if 0<=dt<0.4: beat=max(beat,1-dt/0.4)
    rng=random.Random(boil*7+3)
    img=Image.new("RGBA",(W,H),(255,255,255,255)); i,a,b=scene_of(tb); lt=tb-a; d=ImageDraw.Draw(img)
    zoom=1.0; zc=(270,480); sh=0; PLACED.clear()
    if i==0:   # Скучаю не по попсу
        stars(img,boil,beat)
        head(img,330+10*math.sin(tb*2.5),520+12*math.sin(tb*4),150,rng,boil,beat,False,"smirk")
        poster(img,120+8*math.sin(tb*3),450+10*math.cos(tb*3.5),.9,rng,lt>1.0)  # ниже верхнего слова (19.11)
        zoom=1+0.5*ease((lt-2.4)/0.5); zc=(330,500)
        
    elif i==1: # куча экса, педагогия
        n=min(8,1+int(lt/0.28)); books(img,270+10*math.sin(tb*3),680+6*math.sin(tb*7),n,rng,1.0)
        head(img,270+30*math.sin(tb*3),330+14*math.sin(tb*5)-max(0,(1-lt/0.4))*200,90,rng,boil,beat,False,"open",False)
        sh=2+beat*4; zoom=1+0.3*ease((lt-2.1)/0.3); zc=(270,500)
    elif i==2: # пародия, великий как рапсодия
        if lt<1.5:
            mask(img,170+14*math.sin(tb*3),420+12*math.sin(tb*5),1.3,rng,True); mask(img,380-14*math.sin(tb*3),460+12*math.cos(tb*5),1.0,rng,False); zoom=1+0.4*ease(lt/1.5); zc=(270,440)
        else:
            road(img,tb,1200,rng); car(img,300+(lt-1.5)*60,560,.85,rng,tb,boil,beat,True,-0.03); crown(img,330+(lt-1.5)*60,330,1.2,rng); speedlines(img,tb,rng,8)
            sh=4
        
    elif i==3: # слюни по мелодии: ноты, погоня
        road(img,tb,1500,rng,650)
        for k in range(5): note(img,(80+k*120+(tb*160)%120)%540,330+math.sin(tb*5+k)*60,22+beat*10,rng,[PINK,YEL,MINT][k%3])
        p=(lt/5.7); car(img,130+p*300,545+math.sin(tb*30)*5,.8,rng,tb,boil,beat,True,-0.03)
        gator(img,-40+p*180,800,.6,rng,tb,1); tiger(img,40+p*60+math.sin(tb*5)*15,640,.5,rng,tb)
        speedlines(img,tb,rng,6+int(beat*6)); sh=3+beat*5
        if lt>5.0: zoom=1.0+0.3*ease((lt-5.0)/0.6); zc=(300,520)
        
    elif i==4: # Стою на своём, слова обретают кожу
        stars(img,boil,beat)
        g=ease(lt/0.6); head(img,270+14*math.sin(tb*2.2),480+12*math.sin(tb*4.5),150+g*40+beat*6,rng,boil,beat,True,"smirk")
        for s in(-1,1): d.polygon([(270+s*170,880),(270+s*215,640),(270+s*260,640),(270+s*215,880)],outline=BLK,fill=(255,255,255)); line(d,[(270+s*170,880),(270+s*215,640)],rng,4,1)
        zoom=1+0.25*ease((lt-1.0)/3.0); zc=(270,500)
        
    elif i==5: # мурашки, стою дороже
        shake=rng.uniform(-6,6) if lt<1.6 else 0
        head(img,270+shake+10*math.sin(tb*3),500+10*math.sin(tb*5),170,rng,boil,beat,True,"open" if lt<1.6 else "smirk")
        for k in range(14):
            r=random.Random(k*17); x=r.randint(120,420); y=r.randint(380,740); d.ellipse((x-5,y-5,x+5,y+5),fill=MINT if lt<1.6 else YEL,outline=BLK)
        if lt>1.6: tag(img,150,820,1.0,rng); gem(img,400,820,.9,rng)
        sh=3 if lt<1.6 else 0
    elif i==6: # покупают мой стиль
        for k in range(10):
            r=random.Random(k*5); y=(r.randint(0,900)+tb*400)%960; coin(img,r.randint(40,500),y,22+r.randint(0,10),rng)
        for k,c in enumerate([PINK,MINT,YEL]): bag(img,110+k*160,700-abs(math.sin(tb*6+k))*30,1.0,rng,c)
        car(img,270+14*math.sin(tb*2),500+8*math.sin(tb*6),.8,rng,tb,boil,beat,False,0.02*math.sin(tb*4))
        sh=2+beat*3; zoom=1+0.3*ease((lt-3.9)/0.5); zc=(270,480)
    else:      # GPT, искусственный интеллект
        if lt<1.8:
            robot(img,270+12*math.sin(tb*2.5),520+12*math.sin(tb*4),1.5,rng,beat); sh=3
        else:
            pat=Image.new("RGBA",(W,H),GRN+(255,)); pd=ImageDraw.Draw(pat)
            sy=int(tb*50)%36; sx=int(tb*30)%36
            for yy in range(-40,H,36):
                for xx in range(-40,W,36):
                    o=((yy//36)%2)*18; pd.ellipse((xx+o+sx,yy+sy,xx+o+sx+12,yy+sy+12),fill=(150,235,120))
            img.paste(pat,(0,0))
    drift(img,tb,rng)
    if lt<0.3:  # въезд плана слайдом (как в рефе: герой въезжает)
        sl=Image.new("RGBA",(W,H),(255,255,255,255)); sl.alpha_composite(img,(int((1-ease(lt/0.3))*160),0)); img=sl
    draw_words(img,t,rng)
    img=cam(img,zoom,zc[0],zc[1],sh,rng,tb)
    return img.convert("RGB").resize((1080,1920),Image.NEAREST)
if __name__=="__main__":
    import sys
    only=[int(v) for v in sys.argv[1:]]
    if only:
        for f in only: draw_frame(f).save(f"{TMP}/chk{f}.png")
        sys.exit()
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-framerate",str(FPS),"-i","-","-ss",str(T0),"-t",str(DUR),"-i",WAV,
     "-map","0:v","-map","1:a","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-af","afade=t=in:d=0.2,afade=t=out:st=29.4:d=0.6","-c:a","aac","-shortest",OUT],stdin=subprocess.PIPE)
    for f in range(int(DUR*FPS)): p.stdin.write(draw_frame(f).tobytes())
    p.stdin.close(); p.wait(); print("ok",OUT)
