import os
import cv2,numpy as np,subprocess,glob,os,math,random
W,H,F=1080,1920,30
def write(name,frames):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',os.environ.get('MK_ASSETS','/home/claude/mkwork/assets')+'/el/fx3/'+name+'.mp4'],stdin=subprocess.PIPE)
    for fr in frames: p.stdin.write(fr.tobytes())
    p.stdin.close();p.wait()
def place(img,s,dx=0,dy=0,a=1.0):
    h,w=img.shape[:2];M=np.float32([[s,0,(W-w*s)/2+dx],[0,s,(H-h*s)/2+dy]])
    out=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0))
    return out if a>=0.999 else cv2.convertScaleAbs(out,alpha=a)
ease=lambda t:1-(1-t)**3
def fade(t,fi,fo,T):return min(1,t/fi if fi else 1,(T-t)/fo if fo else 1)
for f in sorted(glob.glob('*.png')):
    img=cv2.imread(f);base=f[:-4];k=base
    fr=[]
    if 'ring' in k:
        T=1.1
        for i in range(int(T*F)):t=i/F;fr.append(place(img,0.45+0.85*ease(t/T),a=fade(t,0.08,0.55,T)))
    elif 'sparks' in k or 'shatter' in k:
        T=1.2
        for i in range(int(T*F)):t=i/F;fr.append(place(img,0.75+0.55*ease(t/T),a=fade(t,0.05,0.6,T)))
    elif 'smoke' in k:
        T=2.5
        for i in range(int(T*F)):t=i/F;fr.append(place(img,1.0+0.08*t/T,dy=120-200*t/T,a=0.9*fade(t,0.5,0.8,T)))
    elif 'bokeh' in k:
        T=3.0
        for i in range(int(T*F)):t=i/F;fr.append(place(img,1.05+0.05*t/T,dx=-60+120*t/T,dy=40-80*t/T,a=0.8*fade(t,0.6,0.8,T)))
    elif 'lens' in k:
        T=1.0
        for i in range(int(T*F)):t=i/F;fr.append(place(img,1.15,dx=-380+760*ease(t/T),a=fade(t,0.15,0.4,T)))
    elif 'leak' in k:
        T=2.0
        for i in range(int(T*F)):t=i/F;fr.append(place(img,1.1,dx=-150+300*t/T,a=math.sin(math.pi*t/T)**1.5))
    elif 'glitch' in k:
        T=0.6;random.seed(len(base))
        for i in range(int(T*F)):
            t=i/F;on=random.random()<0.75
            fr.append(place(img,1.0,dx=random.randint(-60,60),a=(0.9 if on else 0.15)*fade(t,0.0,0.15,T)))
    write(base,fr);print(base,len(fr))
