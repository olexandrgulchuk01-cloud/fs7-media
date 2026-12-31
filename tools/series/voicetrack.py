import os, numpy as np, subprocess, wave, json
SR=48000; R=os.environ.get('WORK','/home/claude/work')
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-ar',str(SR),R+'/_t.wav'],check=True)
    w=wave.open(R+'/_t.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
def fd(x,ms=12):
    n=int(SR*ms/1000); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x
def cut(x,a,b): return fd(x[int(a*SR):int(min(b,len(x)/SR)*SR)])
n=load(R+'/narrator.mp3'); pk=np.percentile(np.abs(n),99.9)
def lvl(x,g=0.92): return x/np.percentile(np.abs(x),99.9)*pk*g
mk=lvl(load(R+'/marko.mp3')); ya=lvl(load(R+'/yarema_old.wav')); bt=lvl(load(R+'/batko.mp3')); mm=lvl(load(R+'/mama.mp3'),0.85)
NS=json.load(open(R+'/nsent.json'))
# narrator chunks split at sentence ends (index of sentence after which a character line comes)
ins={11:[('m',mk,0,2.19,'«Скільки коштує полагодити?»')],
     13:[('y',ya,0,1.36/0.9*0.9+0.05,'«Розкажи, чий він».'),('m',mk,2.99,3.61,'«Батьків».')],
     18:[('b',bt,0,1.86,'«Тоді ти мені не син».')],
     27:[('mm',mm,0,2.42,'«Батько його зняв. Уперше».')],
     34:[('y',ya,None,None,'«На речі, яку збираються викинути, таке не дряпають».')],
     38:[]}
GAP=0.35
segs=[]; sent=[]; t=0.0; prev=0.0
def nar_end(k): return NS[k][2]
k0=0; cursor=0.0
pieces=[]
bounds=sorted(ins)+[len(NS)-1]
start_k=0
for b in bounds:
    a_t=NS[start_k][1] if start_k>0 else 0.0
    e_t=NS[b][2]+0.05 if b<len(NS)-1 else len(n)/SR
    shift=t-a_t
    pieces.append((cut(n,a_t,e_t),t))
    for s,a,c in NS[start_k:b+1]: sent.append((s,round(a+shift,2),round(c+shift,2)))
    t+=e_t-a_t
    if b in ins:
        for who,x,a,c,txt in ins[b]:
            if a is None:
                # yarema second phrase: after the first silence
                a=2.07/1.0; c=len(x)/SR
                o=subprocess.run(['ffmpeg','-i',R+'/yarema_old.wav','-af','silencedetect=n=-38dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
                import re; ends=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',o)]; a=ends[0]-0.05
            if who=='y' and c is not None and a==0: 
                o=subprocess.run(['ffmpeg','-i',R+'/yarema_old.wav','-af','silencedetect=n=-38dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
                import re; c=float(re.findall(r'silence_start: ([\d.]+)',o)[0])+0.05
            t+=GAP; seg=cut(x,a,c); pieces.append((seg,t)); sent.append((txt,round(t,2),round(t+len(seg)/SR,2))); t+=len(seg)/SR
        t+=GAP + (0.9 if b==38 else 0)
    start_k=b+1
DUR=t+2.3  # breathing tail then hard cut
N=int(DUR*SR); out=np.zeros(N)
for seg,at in pieces:
    i=int(at*SR); out[i:i+len(seg)]+=seg[:N-i]
np.save(R+'/dialog.npy',out)
json.dump({'sent':sent,'dur':round(DUR,2)},open(R+'/sent.json','w'),ensure_ascii=False)
for s in sent: print(s)
print('DUR',DUR)
