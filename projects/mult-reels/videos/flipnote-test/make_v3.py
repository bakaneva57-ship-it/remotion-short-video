# Flipnote v3: кадры по тексту трека (Too Slow, 2.2-10.0 с трека), крутая героиня: погоня, пушка, аллигаторы, тигр, авария. Python+numpy+PIL+ffmpeg
import numpy as np, wave, subprocess, math, random, os, json
from PIL import Image, ImageDraw, ImageFont, ImageChops
HERE=os.path.dirname(os.path.abspath(__file__))
WAV="/Users/darabakaneva/Desktop/DASH BASH - TO SLOW d1.wav"
OUT=os.path.expanduser("~/Movies/Ролики/ЧЕРНОВИКИ/flipnote-test-v3.mp4")
T0=0.2; DUR=10.0; FPS=30; W,H=540,960
TMP="/private/tmp/claude-501/-Users-darabakaneva-content-factory/3d3bf837-c8ae-47ca-91f2-949fea2ccf26/scratchpad/fl3"
os.makedirs(TMP,exist_ok=True)
subprocess.run(["ffmpeg","-y","-v","error","-ss",str(T0),"-t",str(DUR),"-i",WAV,"-ac","1","-ar","22050",TMP+"/s.wav"],check=True)
w=wave.open(TMP+"/s.wav"); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); sr=w.getframerate()
n=512; fr=[np.abs(np.fft.rfft(x[i:i+1024]*np.hanning(1024))) for i in range(0,len(x)-1024,n)]
fl=np.array([np.maximum(fr[i]-fr[i-1],0).sum() for i in range(1,len(fr))]); fl/=fl.max()
tt=(np.arange(1,len(fr))*n+512)/sr
beat_all=[tt[i] for i in range(len(fl)) if fl[i]>0.35 and (i==0 or fl[i]>=fl[i-1]) and (i==len(fl)-1 or fl[i]>=fl[i+1])]
# слова с таймкодами из распознавания (время трека -> время клипа)
J=json.load(open(HERE+"/track-lyrics.json"))
WORDS=[(w_["start"]-T0,w_["word"].strip()) for s in J["segments"] for w_ in s.get("words",[]) if T0<=w_["start"]<T0+DUR-0.1]
print("words",[(round(a,2),b) for a,b in WORDS])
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
def cam(img,zoom,cxp,cyp,sh,rng):
    # вылет/пролёт камеры: зум в точку (cxp,cyp) + дрожь
    if zoom<=1.001 and sh==0: return img
    zoom=max(zoom,1.0); cw,ch=W/zoom,H/zoom
    x0=min(max(cxp-cw/2+rng.uniform(-sh,sh),0),W-cw); y0=min(max(cyp-ch/2+rng.uniform(-sh,sh),0),H-ch)
    return img.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((W,H),Image.NEAREST)
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def burst_text(img,txt,cx,cy,fs,rng,col,rot=0,age=1):
    # пухлый вылетающий текст
    tmp=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(tmp); font=ImageFont.truetype(f2,fs)
    tw=d.textlength(txt,font=font)
    cy=max(175+fs/2,min(cy,700-fs/2)); cx=max(45+tw/2,min(cx,W-75-tw/2))  # безопасная зона Reels с запасом на наезд камеры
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
    line(d,[(x,y+fs+8),(x+tw*.5,y+fs+14),(x+tw,y+fs+7)],rng,3,2)
PLAN=[(0,2.0),(2.0,3.1),(3.1,5.4),(5.4,6.9),(6.9,8.6),(8.6,10.0)]
def scene_of(t):
    for i,(a,b) in enumerate(PLAN):
        if a<=t<b: return i,a,b
    return len(PLAN)-1,PLAN[-1][0],PLAN[-1][1]
def words_in(t0,t1):
    return [(a,b) for a,b in WORDS if t0<=a<t1]
def draw_frame(f):
    t=f/FPS; boil=f//3; tb=boil*3/FPS
    beat=0.0
    for b in beat_all:
        dt=tb-b
        if 0<=dt<0.4: beat=max(beat,1-dt/0.4)
    rng=random.Random(boil*7+3)
    img=Image.new("RGBA",(W,H),(255,255,255,255)); i,a,b=scene_of(tb); lt=tb-a; d=ImageDraw.Draw(img)
    zoom=1.0; zc=(270,480); sh=0
    ws=words_in(a,b); cur=[(wt,w_) for wt,w_ in ws if wt<=tb]
    if i==0:
        stars(img,boil,beat)
        cy=560+math.sin(tb*8)*3
        car(img,290,cy,1.15,rng,tb,boil,beat,False,0,False)
        hx,hy=290+20*1.15,cy-72*1.15
        head(img,hx,hy,42,rng,boil,beat,True,"smirk",False)
        gun(img,hx+30,hy-30,-0.9+beat*0.2,rng,0.9)
        zoom=1+1.9*(1-ease(tb/1.8)); zc=(hx,hy)
    elif i==1:
        stars(img,boil,beat)
        head(img,270,500,190,rng,boil,beat,True,"open" if beat>.3 else "smirk")
        g=ease(lt/0.5)
        gun(img,150+g*0,880-g*330,-math.pi/2+0.15,rng,1.2+g*1.6)
        if lt>0.46: flash(img,380,350,90+beat*60,rng)
        for wt,wd in cur:
            sc=1+max(0,.25-(tb-wt))*3
            if wd.lower().startswith("too"): burst_text(img,"TOO",400,215,int(100*sc),rng,YEL,-6)
            else: burst_text(img,"SLOW!",270,640,int(110*sc),rng,PINK,5)
        zoom=1.0+0.4*ease((lt-0.95)/0.15); zc=(270,500)
    elif i==2:
        road(img,tb,900,rng)
        bob=math.sin(tb*30)*5
        car(img,330,545+bob,.85,rng,tb,boil,beat,False,-0.02)
        tiger(img,90+math.sin(tb*5)*18,630,.55,rng,tb)
        gator(img,60,880,.6,rng,tb,1)
        speedlines(img,tb,rng,6+int(beat*6))
        pos=[(80,175),(250,215),(80,290),(250,330),(80,400),(70,480),(80,630),(250,640),(70,590),(240,650),(60,175)]
        pos=[(80,180),(260,235),(80,305),(260,365)]  # v3.1: на экране последние 4 слова, не наезжают на машину
        for k,(wt,wd) in enumerate(cur[-4:]): small_text(img,wd,pos[k][0],pos[k][1],rng)
        sh=3+beat*6; zoom=1.0+0.25*ease((lt-2.0)/0.3); zc=(330,500)
    elif i==3:
        p=ease(lt/1.45)
        road(img,tb,2200,rng,700)
        cx=-260+p*900; sc=0.5+p*1.5
        speedlines(img,tb,rng,12)
        car(img,cx,560+(1-p)*120,sc,rng,tb,boil,beat,True,-0.05)
        for wt,wd in cur[-1:]:
            sc2=1+max(0,.3-(tb-wt))*2.5; txt=wd.upper()
            burst_text(img,txt,270,230 if txt!="LOCKED!" else 650,int(84*sc2),rng,[PINK,YEL,MINT][len(cur)%3],-4)
        sh=6; 
    elif i==4:
        # болото с аллигаторами, машина прыгает
        fillm(img,lambda dd: dd.rectangle((0,700,W,H),fill=255),(120,210,190),0.6)
        line(d,[(0,700),(W,700)],rng,4,2)
        for k in range(3): gator(img,100+k*170,790+k*60,.55,rng,tb+k*.7,-1 if k%2 else 1)
        p=lt/1.7; cx=-100+p*740; cy=430-math.sin(min(p,1)*math.pi)*200
        car(img,cx,cy,.8,rng,tb,boil,beat,True,-0.3+p*0.55)
        gun(img,cx+40,cy-110,-0.2,rng,.9)
        if beat>0.5: flash(img,cx+150,cy-130,55,rng)
        for wt,wd in cur[-2:]:
            k=cur.index((wt,wd)); burst_text(img,wd.upper(),270,230+ (k%2)*400,86,rng,[YEL,PINK,MINT,YEL][k%4],3)
        sh=4; zoom=1.0+0.5*ease((lt-1.45)/0.25); zc=(cx+100,cy)
    else:
        if lt<0.55:
            ph=lt/0.55
            fillm(img,lambda dd: dd.rectangle((0,700,W,H),fill=255),(150,150,160),0.3)
            boom(img,270,520,60+ph*330,rng,ph)
            car(img,200+ph*60,520,.7,rng,tb,boil,beat,False,.5+ph*1.2,False)
            hx=270+ph*230; hy=420-math.sin(ph*math.pi)*260
            head(img,hx,hy,80,rng,boil,beat,True,"open",False)
            sh=8; zoom=1+0.2*ph
        else:
            pat=Image.new("RGBA",(W,H),GRN+(255,)); pd=ImageDraw.Draw(pat)
            for yy in range(-40,H,36):
                for xx in range(-40,W,36):
                    o=((yy//36)%2)*18; pd.ellipse((xx+o,yy,xx+o+12,yy+12),fill=(150,235,120))
            img.paste(pat,(0,0))
            lines={"Catch":("CATCH",230,YEL),"me":("ME",340,PINK),"if":("IF",450,YEL),"you":("YOU",560,PINK),"can!":("CAN!",670,YEL)}
            for wt,wd in cur:
                key=wd if wd in lines else wd
                if wd in lines:
                    txt,yy,col=lines[wd]; sc=1+max(0,.2-(tb-wt))*2
                    burst_text(img,txt,270+rng.uniform(-3,3),yy,int(100*sc),rng,col,[-4,3,-2,4,-3][list(lines).index(wd)])
            head(img,270,130,50,rng,boil,beat,True,"smirk",False) if False else None
    # слова в сценах 0 нет; общий вылет-контур
    img=cam(img,zoom,zc[0],zc[1],sh,rng)
    return img.convert("RGB").resize((1080,1920),Image.NEAREST)
if __name__=="__main__":
    frames=int(DUR*FPS)
    for f in range(frames): draw_frame(f).save(f"{TMP}/f{f:04d}.png")
    subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",TMP+"/f%04d.png","-ss",str(T0),"-t",str(DUR),"-i",WAV,
     "-map","0:v","-map","1:a","-c:v","libx264","-pix_fmt","yuv420p","-crf","16","-af","afade=t=in:d=0.2,afade=t=out:st=9.5:d=0.5","-c:a","aac","-shortest",OUT],check=True)
    print("ok",OUT)
