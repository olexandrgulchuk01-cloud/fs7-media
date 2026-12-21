import numpy as np, wave
import json,os
SR=48000
TM=json.load(open('timing.json')) if os.path.exists('timing.json') else {'L':[0,4.0,5.8,7.6,12.2,16.0,20.4,22.6,28.4,33.4],'END':39.6}
L=TM['L']; END=TM['END']; DUR=END+0.3
out=np.zeros(int(SR*DUR))
rng=np.random.default_rng(7)
def add(sig,t,g=1.0):
    i=int(t*SR); n=min(len(sig),len(out)-i); out[i:i+n]+=sig[:n]*g
def env(n,a=0.003,d=0.1):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def noise(n): return rng.standard_normal(n)
def lp(x,k):  # simple one-pole lowpass
    y=np.zeros_like(x); c=k
    for i in range(1,len(x)): y[i]=y[i-1]+c*(x[i]-y[i-1])
    return y
def snap():
    n=int(.08*SR); return (noise(n)-lp(noise(n),.2))*env(n,.0005,.012)*1.2
def whoosh(d=.5,up=True):
    n=int(d*SR); x=noise(n); t=np.linspace(0,1,n)
    k=0.02+0.25*(t if up else 1-t); y=np.zeros(n)
    for i in range(1,n): y[i]=y[i-1]+k[i]*(x[i]-y[i-1])
    return y*np.sin(np.pi*t)**2*0.9
def glitch(d=.4):
    n=int(d*SR); t=np.arange(n)/SR
    s=np.sign(np.sin(2*np.pi*(180+900*rng.random(n)//100*100)*t))*0.25
    s*= (rng.random(n//400+1).repeat(400)[:n]>.4)
    return s*np.exp(-t/0.25)
def boom():
    n=int(1.0*SR); t=np.arange(n)/SR; f=110*np.exp(-t*6)+38
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.35)*1.1
def ding(f=1320):
    n=int(.7*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.01*t))*np.exp(-t/0.18)*0.35
def shimmer(d=1.4):
    n=int(d*SR); t=np.arange(n)/SR; s=np.zeros(n)
    for k,f in enumerate([880,1108,1318,1760,2217]):
        s+=np.sin(2*np.pi*f*t+k)*np.exp(-((t-0.15*k-0.2)**2)/0.08)
    return s*0.18*np.minimum(1,t/0.05)
def key():
    n=int(.03*SR); return (noise(n)-lp(noise(n),.3))*env(n,.0003,.006)*0.35
def thud():
    n=int(.4*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*70*t)*np.exp(-t/0.09)*0.9
def buzz():
    n=int(.35*SR); t=np.arange(n)/SR; return np.sign(np.sin(2*np.pi*140*t))*0.12*np.exp(-t/0.3)
def pop_():
    n=int(.12*SR); t=np.arange(n)/SR; f=400+900*t/0.12
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.04)*0.5
def bloop():
    n=int(.25*SR); t=np.arange(n)/SR; f=900*np.exp(-t*12)+300
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.08)*0.45
# events
add(whoosh(.5),0.0,.5); add(snap(),0.36,1.0); add(boom(),0.38,.9); add(shimmer(1.4),0.4,.7); add(whoosh(.4),0.42,.5)
for tt in L[1:]: add(whoosh(.35),tt-.05,.5); add(pop_(),tt+.05,.3)
for tt in [1.35,1.6,1.85,2.1,2.35,2.6]: add(bloop(),tt,.4)
add(boom(),2.9,.9); add(snap(),2.92,.7)
add(pop_(),3.8,.45); add(whoosh(.5),6.3,.5); add(ding(1568),6.75,.45); add(pop_(),6.9,.4)
add(ding(1760),8.6,.6); add(ding(1975),8.75,.5); add(glitch(.2),8.95,.3)
add(pop_(),11.2,.45)
for i in range(10): add(key(),11.6+i*.05,.35)
add(boom(),11.6,.6)
for i in range(int(2.9/0.06)): add(key(),13.3+i*0.06+rng.random()*0.01,.4)
add(pop_(),16.45,.45)
for i in range(int(3.0/0.05)): add(key(),16.6+i*0.05+rng.random()*0.01,.32)
for tt in [18.54,19.3]: add(pop_(),tt,.5); add(ding(1568),tt+.1,.3)
for i in range(9): add(snap(),20.1+i*.12,.25)
add(ding(1760),22.7,.5); add(shimmer(1.2),22.75,.6)
add(boom(),23.5,.8); add(shimmer(1.6),23.6,.8)
for tt in [23.68,24.6,25.3]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),28.1,.5); add(ding(1568),28.2,.4)
# music bed 96 bpm
bpm=96; beat=60/bpm; t=np.arange(len(out))/SR
mus=np.zeros(len(out))
kick_n=int(.35*SR); kt=np.arange(kick_n)/SR; kick=np.sin(2*np.pi*np.cumsum(55+90*np.exp(-kt*30))/SR)*np.exp(-kt/0.12)
hat_n=int(.05*SR); hat=(noise(hat_n)-lp(noise(hat_n),.5))*np.exp(-np.arange(hat_n)/SR/0.012)*0.25
b=0.0
while b<DUR-1:
    i=int(b*SR)
    if int(round(b/beat))%2==0: 
        n=min(kick_n,len(mus)-i); mus[i:i+n]+=kick[:n]*0.8
    j=int((b+beat/2)*SR); n=min(hat_n,len(mus)-j)
    if n>0: mus[j:j+n]+=hat[:n]
    b+=beat
# pad chords
chords=[(220,261.6,329.6),(196,246.9,293.7),(174.6,220,261.6),(196,246.9,329.6)]
bar=beat*4
for ci in range(int(DUR/bar)+1):
    f=chords[ci%4]; s=int(ci*bar*SR); e=min(len(mus),int((ci+1)*bar*SR)); tt=np.arange(e-s)/SR
    pad=sum(np.sin(2*np.pi*x*tt)+.3*np.sin(2*np.pi*x*2*tt) for x in f)*0.06
    pad*=np.minimum(1,tt/0.4)*np.minimum(1,(bar-tt)/0.4)
    mus[s:e]+=pad
mus*=np.minimum(1,t/1.0)*np.clip((DUR-t)/1.5,0,1)
def wr(fn,x):
    x=np.clip(x,-1,1); w=wave.open(fn,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
wr('sfx.wav',out*0.55); wr('music.wav',mus*0.5)
