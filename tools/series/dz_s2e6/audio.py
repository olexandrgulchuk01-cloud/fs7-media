import numpy as np, wave, subprocess, json
from scipy.signal import butter, sosfilt
SR=48000; R='/home/claude/work'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']; N=int(SR*DUR)
rng=np.random.default_rng(44); t=np.arange(N)/SR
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
dl=np.interp(t,[0,4,20,35,50,62,75,90,100,105,112,DUR],[-30,-31,-28,-31,-30,-31,-30,-28,-27,-26,-28,-40])
bed(drone*db(dl)*.7,0)
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((146.8,0),(174.6,1),(220,2))) *(0.6+0.4*np.sin(2*np.pi*0.06*t))
bed(pad*(win(0,4.2,.1,1)*0.7+win(st('N5'),st('L2'),1,0.6)+win(st('N12'),st('N14'),1,0.6)*1.2+win(st('N15'),DUR-3,1,2)*1.1)*db(-37),0)
mel=[(0.3,293.7),(st('N3'),233.1),(st('L1'),261.6),(st('N5'),220),(st('N6b'),196),(st('N8b'),174.6),(st('L2'),220),(st('N9'),196),(st('S1'),261.6),(st('N13'),349.2),(st('N13b'),293.7),(st('N15'),220),(st('N16'),196),(st('N16')+3.0,174.6)]
for at,f in mel: add(note(f)*0.5,at,-29,pan=-0.2); add(note(f/2)*0.4,at,-31,pan=0.2)
# furnace crackle in the workshop
cr=np.zeros(N)
for a in rng.uniform(0,DUR,900):
    n=int(rng.uniform(0.004,0.02)*SR); k=np.arange(n)/SR
    x=bp(rng.normal(0,1,n),800,6000)*np.exp(-k*300)*rng.uniform(0.2,1); i=int(a*SR); cr[i:i+n]+=x[:max(0,N-i)]
shop=win(0,st('N5')-0.4)+win(st('L2')-0.3,st('N9')-0.5)+win(st('N14')-0.4,st('N15')-0.6)+win(st('N16')-0.4,DUR)
bed(cr*shop,-30)
# whispering children in the glass
wh=norm(bp(rng.normal(0,1,N),300,3000))*(0.5+0.5*np.abs(np.sin(2*np.pi*1.7*t))*np.abs(np.sin(2*np.pi*0.9*t+1)))
bed(wh*win(st('N1b'),st('N4'),0.8,1.2),-35)
# classroom memory: murmur + clock tick
fb=win(st('N5')-0.4,st('L2')-0.4)
bed(norm(bp(rng.normal(0,1,N),250,1800))*fb,-40)
k=np.arange(int(0.03*SR))/SR; tick=norm(bp(rng.normal(0,1,len(k)),1500,6000)*np.exp(-k*200))
tt=st('N5')
while tt<st('N7'): add(tick,tt,-36,pan=0.4); tt+=1.0
# paper tear
k=np.arange(int(0.6*SR))/SR
tear=norm(bp(rng.normal(0,1,len(k)),900,7000)*(0.5+0.5*rng.random(len(k)))*np.sin(np.pi*k/0.6))
add(tear,st('N7')+2.2,-24); add(tear,st('T3')-0.25,-26,pan=0.2)
# laugh-like crowd burst (filtered noise bursts)
for j in range(8): 
    kk=np.arange(int(0.18*SR))/SR; add(norm(bp(rng.normal(0,1,len(kk)),400,2500))*np.sin(np.pi*kk/0.18),st('N8')+0.1+j*0.17,-34,pan=rng.uniform(-.5,.5))
# bus engine rumble
bus=norm(lp(rng.normal(0,1,N),120))*(0.8+0.2*np.sin(2*np.pi*0.7*t))
bed(bus*win(st('N9')-0.4,st('N10')-0.3,0.5,0.6),-29)
# winter outskirts: wind + steps
wind=norm(lp(rng.normal(0,1,N),500))*(0.7+0.3*np.sin(2*np.pi*0.15*t))
bed(wind*win(st('N10')-0.3,st('S1'),0.5,0.6),-31)
k=np.arange(int(0.22*SR))/SR
step=norm(bp(rng.normal(0,1,len(k)),200,3000)*np.exp(-k*22))
for j in range(5): add(step,st('N10b')+0.2+j*0.55,-31,pan=(-0.15 if j%2 else 0.15))
# door creak
k=np.arange(int(1.2*SR))/SR
creak=norm(np.sin(2*np.pi*np.cumsum(220+80*np.sin(2*np.pi*3*k))/SR)*bp(rng.normal(0,1,len(k)),300,2500)*np.sin(np.pi*k/1.2))
add(creak,st('N11')-0.1,-28,pan=0.3)
# warm room tone in the studio
bed(norm(lp(rng.normal(0,1,N),300))*win(st('S1')-0.2,st('N14')-0.4,0.4,0.6),-42)
k=np.arange(int(0.7*SR))/SR
crack=norm(bp(rng.normal(0,1,len(k)),2000,10000)*np.exp(-k*14))
add(boom(1.6,58,34),st('N4')-0.1,-19); add(crack,st('N4')-0.05,-24)
add(boom(1.2,50,34),st('T2')-0.05,-25)
add(boom(1.0,48,34),st('T3')+3.0,-26)
add(boom(2.0,52,30),st('N14')-0.3,-21); add(crack,st('N14')+1.0,-25)
add(boom(2.2,46,30),st('N14b')+3.4,-22)
# voice + duck
v=np.load(R+'/dialog.npy'); voice=np.zeros(N); voice[:min(len(v),N)]=v[:N]
venv=lp(np.abs(voice),6,1); venv/=venv.max()+1e-9
duck=1-0.45*np.clip(venv*4,0,1); L*=duck; Rr*=duck
mix=np.stack([L+voice*db(-1),Rr+voice*db(-1)],1)
mix*=np.interp(t,[0,DUR-2.5,DUR-0.2,DUR],[1,1,0,0])[:,None]
mix=mix/max(1.0,np.max(np.abs(mix))/0.97)
with wave.open(R+'/mix_raw.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'/mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',R+'/mix.wav'],check=True)
print('mix ok')
