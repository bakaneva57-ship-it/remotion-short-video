"""Положение лица по кадрам (2 к/с, детектор YuNet models/yunet.onnx): печатает JSON для plan["faces"].
Запуск из engine/remotion: .venv/bin/python scripts/tools/faces_xy.py <видео.mp4> > public/<код>/<имя>-faces.json"""
import sys, subprocess, cv2, numpy as np, json
src = sys.argv[1]
w, h = 270, 480
p = subprocess.Popen(["ffmpeg","-v","error","-i",src,"-vf",f"fps=2,scale={w}:{h}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
det = cv2.FaceDetectorYN.create("models/yunet.onnx","",(w,h),0.6)
out=[]; i=0
while True:
    raw=p.stdout.read(w*h*3)
    if len(raw)<w*h*3: break
    f=np.frombuffer(raw,np.uint8).reshape(h,w,3)
    _,fs=det.detect(f)
    if fs is None: out.append(None)
    else:
        x,y,fw,fh=max(fs,key=lambda r:r[2]*r[3])[:4]
        out.append([round(float((x+fw/2)/w),2),round(float((y+fh/2)/h),2),round(float(fh/h),2)])
    i+=1
json.dump(out,open(sys.argv[2],"w"))
for k in range(0,len(out),2):
    print(f"{k/2:.0f}:{out[k]}", end="  ")
