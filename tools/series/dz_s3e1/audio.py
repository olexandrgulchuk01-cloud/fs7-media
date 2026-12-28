import numpy as np, wave, subprocess, json
from scipy.signal import butter, sosfilt
SR=48000; R='/home/claude/work'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']; N=int(SR*DUR); QT=S['H5']['t1']+1.4
rng=np.random.default_rng(47); t=np.arange(N)/SR
def db(x): return 10**(x/20)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],btype='band',fs=SR,output='sos'),x)
def lp(x,fc,o=2): return sosfilt(butter(o,fc,btype='low',fs=SR,output='sos'),x)
def norm(x): return x/(np.max(np.abs(x))+1e-9)
def win(a,b,fi=0.4,fo=0.6): return np.interp(t,[a-fi,a,b,b+fo],[0,1,1,0],left=0,right=0)
L=np.zeros(N); Rr=np.zeros(N)
def add(sig,at,g=0,pan=0.0):
    i=int(at*SR)
    if i>=N or i<0: return
    sig=sig[:N-i]; L[i:i+len(sig)]+=sig*db(g)*np.sqrt(0.5*(1-pan)); Rr[i:i+len(sig)]+=sig*db(g)*np.sqrt(0.5*(1+pan))
def bed(sig,g): L[:]+=sig*db(g); Rr[:]+=sig*db(g)
def st(i): return S[i]['t0']
def boom(l=2.5,f0=52,f1=32):
    n=int(l*SR);k=np.arange(n)/SR
    return norm(np.sin(2*np.pi*np.cumsum(np.linspace(f0,f1,n))/SR)*np.exp(-k*1.8)*np.minimum(1,k/0.005)+lp(rng.normal(0,1,n),150)*np.exp(-k*8))
def note(f,l=3.5):
    k=np.arange(int(l*SR))/SR
    s=sum(a*np.sin(2*np.pi*f*h*k) for h,a in ((1,1),(2,.35),(3,.12),(4,.05)))
    return s*np.exp(-k*1.1)*np.minimum(1,k/0.008)
# drone + pad (D minor)
drone=np.sin(2*np.pi*36.7*t)+.5*np.sin(2*np.pi*55*t+1)
dl=np.interp(t,[0,4,30,50,70,88,100,DUR],[-29,-31,-31,-30,-29,-27,-26,-34])
bed(drone*db(dl)*.7,0)
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((146.8,0),(174.6,1),(220,2))) *(0.6+0.4*np.sin(2*np.pi*0.06*t))
bed(pad*(win(0,4.0,.1,1)*0.7+win(st('N8'),st('N10'),1,0.6)+win(st('N11'),DUR-1,1,1)*1.2)*db(-37),0)
mel=[(0.3,293.7),(st('H1'),261.6),(st('N3'),220),(st('L1'),196),(st('H2'),233.1),(st('N5'),261.6),(st('N6'),220),(st('C1'),174.6),(st('N8'),196),(st('N9'),220),(st('H3'),261.6),(st('L2'),233.1),(st('N10'),293.7),(st('N11'),261.6),(st('N13'),233.1),(st('L3'),220),(st('H5'),174.6),(QT,146.8)]
for at,f in mel: add(note(f)*0.5,at,-29,pan=-0.2); add(note(f/2)*0.4,at,-31,pan=0.2)
# workshop: furnace crackle
cr=np.zeros(N)
for a in rng.uniform(0,DUR,900):
    n=int(rng.uniform(0.004,0.02)*SR); k=np.arange(n)/SR
    x=bp(rng.normal(0,1,n),800,6000)*np.exp(-k*300)*rng.uniform(0.2,1); i=int(a*SR); cr[i:i+n]+=x[:max(0,N-i)]
shop=win(0,st('N5')-0.4)+win(st('N9')-0.3,DUR)
bed(cr*shop,-31)
# glass shimmer (mirror moments)
sh=norm(bp(rng.normal(0,1,N),3000,9000))*(0.5+0.5*np.abs(np.sin(2*np.pi*2.3*t)))
bed(sh*(win(0,st('H1'),0.2,1.0)+win(st('N3'),st('L1'),0.3,0.8)+win(st('N9'),st('H3'),0.3,0.8)+win(st('N10b'),st('L3'),0.3,0.8)),-38)
# fair: crowd + accordion + carousel bells (memory)
fair=win(st('N5')-0.3,st('N7')-0.2,0.5,0.6)
bed(norm(bp(rng.normal(0,1,N),250,1800))*fair,-37)
acc=sum(np.sin(2*np.pi*f*t)*(1+0.3*np.sin(2*np.pi*6*t)) for f in (293.7,370,440))
bed(norm(acc)*(0.6+0.4*np.sin(2*np.pi*0.5*t))*win(st('N5'),st('N6')-0.4,0.4,0.6),-41)
for j in range(10):
    add(note(1318+(j%3)*330,1.2)*0.3,st('N5')+0.4+j*0.45,-40,pan=(-0.5 if j%2 else 0.5))
bed(norm(bp(rng.normal(0,1,N),250,1800))*win(st('H4')+1.6,st('H4')+3.2,0.2,0.6),-40)
# panic: heartbeat when she turns
k=np.arange(int(0.18*SR))/SR; hb=norm(np.sin(2*np.pi*48*k)*np.exp(-k*25))
for j in range(5): add(hb,st('N6')+0.6+j*0.62,-22); add(hb,st('N6')+0.82+j*0.62,-27)
# winter wind on posters
wind=norm(lp(rng.normal(0,1,N),500))*(0.7+0.3*np.sin(2*np.pi*0.15*t))
bed(wind*win(st('N7')-0.2,st('N7b'),0.4,0.6),-32)
# kitchen: clock ticking + door
k=np.arange(int(0.03*SR))/SR; tick=norm(bp(rng.normal(0,1,len(k)),2000,6000)*np.exp(-k*200))
for j in range(int((st('N9')-st('N7b'))/0.5)): add(tick,st('N7b')+j*0.5,-36 if j%2 else -33,pan=0.3)
k=np.arange(int(1.0*SR))/SR
creak=norm(np.sin(2*np.pi*np.cumsum(220+80*np.sin(2*np.pi*3*k))/SR)*bp(rng.normal(0,1,len(k)),300,2500)*np.sin(np.pi*k/1.0))
add(creak,S['C1']['t1']+0.2,-30,pan=-0.3)
k=np.arange(int(0.3*SR))/SR; slam=norm(bp(rng.normal(0,1,len(k)),80,900)*np.exp(-k*18))
add(slam,S['C1']['t1']+1.0,-22,pan=-0.3)
# frost spreading: icy crackle
fr=np.zeros(N)
for a in rng.uniform(st('N11'),st('N12')+1.5,500):
    n=int(rng.uniform(0.002,0.01)*SR); k=np.arange(n)/SR
    x=bp(rng.normal(0,1,n),3000,12000)*np.exp(-k*500)*rng.uniform(0.2,1); i=int(a*SR); fr[i:i+n]+=x[:max(0,N-i)]
bed(fr,-28)
# finger squeak on frost
k=np.arange(int(1.6*SR))/SR
sq=norm(np.sin(2*np.pi*np.cumsum(1800+400*np.sin(2*np.pi*2*k))/SR)*bp(rng.normal(0,1,len(k)),1500,5000)*np.sin(np.pi*k/1.6))
add(sq,st('N12')+0.3,-36)
for j,f in enumerate([1568,2093,2637]):
    add(note(f,2.5)*0.35,st('N13')+j*0.18,-31,pan=(j-1)*0.3)
add(boom(1.8,58,34),0.05,-20)
add(boom(1.2,50,34),st('H2')-0.05,-24)
add(boom(1.3,50,34),st('N6')-0.05,-24)
add(boom(1.2,48,34),st('C1')-0.02,-25)
add(boom(1.6,50,32),st('L3')-0.05,-21)
add(boom(2.2,46,30),st('H5')-0.05,-20)
add(boom(2.5,44,30),QT-0.3,-24)
# voice + duck
v=np.load(R+'/dialog.npy'); voice=np.zeros(N); voice[:min(len(v),N)]=v[:N]
venv=lp(np.abs(voice),6,1); venv/=venv.max()+1e-9
duck=1-0.45*np.clip(venv*4,0,1); L*=duck; Rr*=duck
mix=np.stack([L+voice*db(-1),Rr+voice*db(-1)],1)
mix*=np.interp(t,[0,DUR-1.8,DUR-0.2,DUR],[1,1,0,0])[:,None]
mix=mix/max(1.0,np.max(np.abs(mix))/0.97)
with wave.open(R+'/mix_raw.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'/mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',R+'/mix.wav'],check=True)
print('mix ok')
