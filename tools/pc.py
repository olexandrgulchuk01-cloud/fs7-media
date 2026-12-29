# usage: pc.py in.mp3 out.wav  — паузи >0.75 с стискаються до ~0.65 с, тиша на початку прибирається
import sys,re,subprocess,numpy as np
from scipy.io import wavfile
i,o=sys.argv[1:3]
subprocess.run(['ffmpeg','-y','-v','error','-i',i,'-ar','48000','-ac','1','/tmp/_pc.wav'],check=True)
r=subprocess.run(['ffmpeg','-i','/tmp/_pc.wav','-af','silencedetect=n=-38dB:d=0.75','-f','null','-'],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',r)]; se=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]
sr,x=wavfile.read('/tmp/_pc.wav'); L=len(x)/sr; cuts=[]
for a,b in zip(ss,se):
    if a<0.05: cuts.append((0,max(0,b-0.03))); continue
    if b>=L-0.05: cuts.append((a+0.4,L)); continue
    cuts.append((a+0.325,b-0.325))
keep=[];cur=0
for a,b in cuts:
    if b>a: keep.append((cur,a)); cur=b
keep.append((cur,L))
y=np.concatenate([x[int(a*sr):int(b*sr)] for a,b in keep if b>a]); wavfile.write(o,sr,y); print(o, round(len(y)/sr,2))
