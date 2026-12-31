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
dl=np.interp(t,[0,4,12,20,30,36,46,52,58,66,72,79,86,DUR],[-30,-31,-29,-33,-30,-32,-31,-29,-27,-26,-29,-30,-27,-40])
bed(drone*db(dl)*.7,0)
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((146.8,0),(174.6,1),(220,2))) *(0.6+0.4*np.sin(2*np.pi*0.06*t))
bed(pad*(win(0,4.2,.1,1)*0.7+win(st('N8'),st('L3'),1,0.6)+win(st('N11'),st('N13'),1,0.6)*1.2+win(st('N14'),DUR-3,1,2)*1.1)*db(-37),0)
mel=[(0.3,293.7),(st('L1'),261.6),(st('N5'),220),(st('N7'),196),(st('N8'),220),(st('I2'),174.6),(st('L4'),220),(st('N11'),261.6),(st('I4'),293.7),(st('N12'),349.2),(st('N14'),293.7),(st('N15'),220),(st('N15')+3.2,196)]
for at,f in mel: add(note(f)*0.5,at,-29,pan=-0.2); add(note(f/2)*0.4,at,-31,pan=0.2)
cr=np.zeros(N)
for a in rng.uniform(0,DUR,900):
    n=int(rng.uniform(0.004,0.02)*SR); k=np.arange(n)/SR
    x=bp(rng.normal(0,1,n),800,6000)*np.exp(-k*300)*rng.uniform(0.2,1); i=int(a*SR); cr[i:i+n]+=x[:max(0,N-i)]
shop=win(0,st('N5')-0.4)+win(st('L3')-0.3,st('N9')-0.5)+win(st('N12')-0.4,st('N14')-0.6)+win(st('N15')-0.4,DUR)
bed(cr*shop,-30)
# rain
rain=norm(bp(rng.normal(0,1,N),400,7000))*(0.8+0.2*np.sin(2*np.pi*0.2*t))
rn=win(st('N9')-0.5,st('N12')-0.4,0.4,0.8)
bed(rain*rn,-27)
drops=np.zeros(N)
for a in rng.uniform(st('N9'),st('N12'),500):
    n=int(0.01*SR); k=np.arange(n)/SR; i=int(a*SR); drops[i:i+n]+=bp(rng.normal(0,1,n),2000,8000)*np.exp(-k*400)*rng.uniform(0.2,1)
bed(drops,-30)
# memory air
fb=win(st('N5')-0.4,st('L3')-0.3)
bed(norm(bp(rng.normal(0,1,N),200,1500))*fb,-39)
k=np.arange(int(0.7*SR))/SR
crack=norm(bp(rng.normal(0,1,len(k)),2000,10000)*np.exp(-k*14))
add(boom(1.6,58,34),st('N4')-0.15,-18); add(crack,st('N4')-0.1,-22)
add(boom(1.2,50,34),st('O5')-0.05,-23)
add(boom(1.4,46,32),st('N3')-0.05,-26)
add(boom(2.0,52,30),st('N12')-0.3,-22)
# paper tear
k=np.arange(int(0.45*SR))/SR
tear=norm(bp(rng.normal(0,1,len(k)),1500,8000)*(0.5+0.5*np.abs(np.sin(2*np.pi*23*k)))*np.sin(np.pi*k/0.45))
add(tear,st('N7')+0.4,-27); add(tear,st('N7')+1.4,-29)
# footsteps splashing
k=np.arange(int(0.18*SR))/SR
spl=norm(bp(rng.normal(0,1,len(k)),300,4000)*np.exp(-k*30))
for j in range(6): add(spl,st('N9')+0.1+j*0.33,-26,pan=(-0.2 if j%2 else 0.2))
# door creak for the man
k=np.arange(int(1.2*SR))/SR
creak=norm(np.sin(2*np.pi*np.cumsum(220+80*np.sin(2*np.pi*3*k))/SR)*bp(rng.normal(0,1,len(k)),300,2500)*np.sin(np.pi*k/1.2))
add(creak,st('N13')+0.2,-29,pan=0.3)
add(boom(2.2,46,30),st('C1')-0.1,-25)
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
