# Проба Flipnote: рисунок от руки, boil, дизеринг, слова по одному на биты. Python+numpy+PIL -> кадры -> ffmpeg
import numpy as np, wave, subprocess, math, random, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
WAV="/Users/darabakaneva/Desktop/DASH BASH - TO SLOW d1.wav"
OUT=os.path.expanduser("~/Movies/Ролики/ЧЕРНОВИКИ/flipnote-test-v1.mp4")
T0=184.9; DUR=10.0; FPS=30; W,H=540,960
TMP="/private/tmp/claude-501/-Users-darabakaneva-content-factory/8497cfb8-5bcd-45a0-936c-a43d607062aa/scratchpad/fl"
os.makedirs(TMP,exist_ok=True)
# --- звук: онсеты
subprocess.run(["ffmpeg","-y","-v","error","-ss",str(T0),"-t",str(DUR),"-i",WAV,"-ac","1","-ar","22050",TMP+"/s.wav"],check=True)
w=wave.open(TMP+"/s.wav"); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); sr=w.getframerate()
n=512; fr=[np.abs(np.fft.rfft(x[i:i+1024]*np.hanning(1024))) for i in range(0,len(x)-1024,n)]
fl=np.array([np.maximum(fr[i]-fr[i-1],0).sum() for i in range(1,len(fr))]); fl/=fl.max()
tt=(np.arange(1,len(fr))*n+512)/sr
ons=[]
for i in np.argsort(-fl):
    if fl[i]<0.15: break
    if tt[i]>0.3 and tt[i]<DUR-0.9 and all(abs(tt[i]-o)>0.85 for o in ons): ons.append(tt[i])
ons=sorted(ons)[:8]
print("onsets",[round(o,2) for o in ons])
# энергия по кадрам для "прыжка"
env=np.array([np.sqrt((x[int(f/FPS*sr):int((f+1)/FPS*sr)]**2).mean()) for f in range(int(DUR*FPS))]); env/=env.max()
beat_all=[tt[i] for i in range(len(fl)) if fl[i]>0.35 and (i==0 or fl[i]>=fl[i-1]) and (i==len(fl)-1 or fl[i]>=fl[i+1])]
PH=["too","slow","i was","scared","to move","so i","made it","myself"]
words=list(zip(ons,PH[:len(ons)]))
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
def girl(img,t,boil,beat):
    rng=random.Random(boil*7+1); d=ImageDraw.Draw(img)
    sw=math.sin(t*2*math.pi*2.0)
    cx=270+sw*10; by=560-beat*14   # бёдра
    hy=300-beat*18; hx=cx+sw*6
    # волосы сзади (длинные)
    hair=Image.new("L",(W,H),0); hd=ImageDraw.Draw(hair)
    hd.ellipse((hx-112,hy-112,hx+112,hy+112),fill=255)
    hd.polygon([(hx-112,hy),(hx+112,hy),(hx+125,hy+260),(hx-125,hy+260)],fill=255)
    img.alpha_composite(dither(hair,(70,70,70),0.14))
    # тело: платье розовое дизер
    body=Image.new("L",(W,H),0); bd=ImageDraw.Draw(body)
    bd.polygon([(cx-30,hy+110),(cx+30,hy+110),(cx+75,by+40),(cx-75,by+40)],fill=255)
    img.alpha_composite(dither(body,PINK,0.75))
    img.alpha_composite(dither(body,(255,120,170),0.2))
    line(d,[(cx-30,hy+110),(cx-75,by+40),(cx+75,by+40),(cx+30,hy+110)],rng,3)
    # ноги
    ph=math.sin(t*2*math.pi*2.0)*18
    line(d,[(cx-30,by+40),(cx-38,by+150),(cx-38+ph,by+240)],rng,3)
    line(d,[(cx+30,by+40),(cx+38,by+150),(cx+38-ph,by+240)],rng,3)
    line(d,[(cx-38+ph,by+240),(cx-65+ph,by+246)],rng,3); line(d,[(cx+38-ph,by+240),(cx+65-ph,by+246)],rng,3)
    # руки (машут на бит)
    a1=-0.4+beat*1.2+sw*0.3; a2=0.4-beat*1.2-sw*0.3
    for s,a in((-1,a1),(1,a2)):
        sx=cx+s*32; sy=hy+125
        ex=sx+s*55*math.cos(a)+0; ey=sy+55*math.sin(a)+30
        hxp=ex+s*45*math.cos(a*1.3); hyp=ey+45*math.sin(a*1.3)-20
        line(d,[(sx,sy),(ex,ey),(hxp,hyp)],rng,3)
        d.ellipse((hxp-9,hyp-9,hxp+9,hyp+9),outline=BLK,fill=(255,255,255),width=3)
    # лицо/голова
    d.ellipse((hx-110,hy-110,hx+110,hy+110),fill=(255,255,255))
    face=Image.new("L",(W,H),0); fd=ImageDraw.Draw(face); fd.ellipse((hx-108,hy-108,hx+108,hy+108),fill=255)
    cheeks=Image.new("L",(W,H),0); cd=ImageDraw.Draw(cheeks)
    cd.ellipse((hx-85,hy+25,hx-35,hy+60),fill=255); cd.ellipse((hx+35,hy+25,hx+85,hy+60),fill=255)
    img.alpha_composite(dither(cheeks,PINK,0.85))
    line(d,circ(hx,hy,110,rng),rng,3,1.8)
    # чёлка и пряди
    bang=Image.new("L",(W,H),0); bgd=ImageDraw.Draw(bang)
    bgd.pieslice((hx-114,hy-114,hx+114,hy+114),180,360,fill=255); bgd.rectangle((hx-114,hy-60,hx+114,hy-30),fill=0)
    bgd.polygon([(hx-114,hy-2),(hx+114,hy-2),(hx+114,hy-62),(hx-114,hy-62)],fill=0)
    bang2=Image.new("L",(W,H),0); b2=ImageDraw.Draw(bang2)
    b2.pieslice((hx-114,hy-114,hx+114,hy+114),180,360,fill=255)
    b2.polygon([(hx-114,hy-58),(hx-70,hy-10),(hx-30,hy-50),(hx+10,hy-5),(hx+50,hy-50),(hx+114,hy-30),(hx+114,hy-114),(hx-114,hy-114)],fill=255)
    bang2=ImageChops.multiply(bang2,face)
    img.alpha_composite(dither(bang2,(60,60,60),0.28))
    line(d,[(hx-112,hy-45),(hx-70,hy-10),(hx-30,hy-50),(hx+10,hy-5),(hx+50,hy-50),(hx+110,hy-28)],rng,3)
    line(d,[(hx-112,hy-10),(hx-125,hy+250)],rng,3); line(d,[(hx+112,hy-10),(hx+125,hy+250)],rng,3)
    # глаза/рот
    blink=(boil%14==0)
    for ex in(-38,38):
        if blink: line(d,[(hx+ex-12,hy+12),(hx+ex+12,hy+12)],rng,3)
        else:
            d.ellipse((hx+ex-9,hy+2,hx+ex+9,hy+26),fill=BLK)
    mo=beat>0.4
    if mo: d.ellipse((hx-14,hy+55,hx+14,hy+80),outline=BLK,fill=(255,120,150),width=3)
    else: line(d,[(hx-18,hy+62),(hx,hy+72),(hx+18,hy+62)],rng,3)
def stars(img,boil,beat):
    rng=random.Random(boil*13); d=ImageDraw.Draw(img)
    for i in range(5):
        r=random.Random(i*99); x=r.randint(40,500); y=r.randint(40,900)
        y+= (boil*3 if False else 0)
        s=8+int(beat*6)
        if abs(x-270)<150 and 150<y<800: continue
        c=[PINK,YEL,MINT][i%3]
        pts=[(x,y-s*2),(x+s*.6,y-s*.6),(x+s*2,y),(x+s*.6,y+s*.6),(x,y+s*2),(x-s*.6,y+s*.6),(x-s*2,y),(x-s*.6,y-s*.6),(x,y-s*2)]
        d.polygon(pts,fill=c); line(d,pts,rng,2,1)
POS=[(32,145),(300,150),(32,700),(290,560),(32,420),(300,330),(32,150),(120,430)]  # безопасная зона Reels: сверху ≥135, снизу ≤750, справа ≥60 (rule:0157)
def word(img,txt,i,boil,age,beat):
    rng=random.Random(boil*5+i); d=ImageDraw.Draw(img)
    big=i>=6
    if big:
        # пухлые буквы на зелёном узоре
        pat=Image.new("RGBA",(W,H),GRN+(255,)); pd=ImageDraw.Draw(pat)
        for yy in range(-40,H,36):
            for xx in range(-40,W,36):
                o=((yy//36)%2)*18
                pd.ellipse((xx+o,yy,xx+o+12,yy+12),fill=(150,235,120))
        img.paste(pat,(0,0))
        fs=108 if len(txt)<7 else 84
        font=ImageFont.truetype(f2,fs)
        tw=d.textlength(txt,font=font); x=(W-tw)/2+rng.uniform(-2,2); y=(380 if i==6 else 560)+rng.uniform(-2,2)+math.sin(age*9)*6
        for k in range(8,0,-1) if False else [0]:
            pass
        d.text((x,y),txt,font=font,fill=(255,255,255),stroke_width=16,stroke_fill=BLK)
        d.text((x,y),txt,font=font,fill=YEL if i==6 else PINK,stroke_width=8,stroke_fill=(255,255,255))
        d.text((x,y),txt,font=font,fill=YEL if i==6 else PINK)
        return
    font=ImageFont.truetype(f1,72 if len(txt)<6 else 60)
    x,y=POS[i]; x+=rng.uniform(-2,2); y+=rng.uniform(-2,2)
    _tw=ImageDraw.Draw(img).textlength(txt,font=font); x=max(48,min(x,W-80-_tw)); y=max(165,min(y,600))
    sz=1+max(0,0.25-age)*1.2
    d.text((x,y),txt,font=font,fill=BLK,stroke_width=1)
    # подчёркивание/кружок
    tw=d.textlength(txt,font=font)
    ul=[(x,y+105),(x+tw*.5,y+112),(x+tw,y+104)]
    line(d,ul,rng,3,2)
frames=int(DUR*FPS)
def cur_word(t):
    c=None
    for i,(o,tx) in enumerate(words):
        if t>=o: c=(i,tx,o)
    return c
# кадры
for f in range(frames):
    t=f/FPS; boil=f//3   # 10 fps перерисовка
    tb=boil*3/FPS
    beat=0.0
    for b in beat_all:
        dt=tb-b
        if 0<=dt<0.4: beat=max(beat,1-dt/0.4)
    img=Image.new("RGBA",(W,H),(255,255,255,255))
    cw=cur_word(tb)
    bigmode=cw and cw[0]>=6
    if not bigmode:
        # бумажная зернистость/дизер-фон
        stars(img,boil,beat)
        girl(img,tb,boil,beat)
    if cw: word(img,cw[1],cw[0],boil,tb-cw[2],beat)
    if bigmode and f%3<3:
        # маленькая девушка в уголке
        pass
    img.convert("RGB").resize((1080,1920),Image.NEAREST).save(f"{TMP}/f{f:04d}.png")
subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",TMP+"/f%04d.png","-ss",str(T0),"-t",str(DUR),"-i",WAV,
 "-map","0:v","-map","1:a","-c:v","libx264","-pix_fmt","yuv420p","-crf","16","-af","afade=t=in:d=0.2,afade=t=out:st=9.5:d=0.5","-c:a","aac","-shortest",OUT],check=True)
print("ok",OUT)
