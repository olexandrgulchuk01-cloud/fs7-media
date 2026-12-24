import numpy as np, wave, subprocess, json
from scipy.signal import butter, sosfilt
SR=48000; R='/home/claude/work'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']; N=int(SR*DUR)
rng=np.random.default_rng(33); t=np.arange(N)/SR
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
dl=np.interp(t,[0,4,14,26,36,46,52,55,64,71,DUR],[-34,-31,-33,-31,-30,-28,-24,-30,-30,-27,-40])
bed(drone*db(dl)*.7,0)
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((146.8,0),(174.6,1),(220,2))) *(0.6+0.4*np.sin(2*np.pi*0.06*t))
bed(pad*(win(0,4.2,.1,1)*0.7+win(st('V1'),st('N9'),1,0.6)+win(st('N11'),DUR-3,1,2)*1.1)*db(-37),0)
mel=[(0.3,293.7),(st('L1'),261.6),(st('N3'),220),(st('N6'),196),(st('P3'),220),(st('N7'),261.6),(st('N8'),293.7),(st('V2'),349.2),(st('N11'),293.7),(st('N12'),261.6),(st('N13'),220),(st('N13')+3.2,196)]
for at,f in mel: add(note(f)*0.5,at,-29,pan=-0.2); add(note(f/2)*0.4,at,-31,pan=0.2)
# workshop: fire crackle
cr=np.zeros(N)
for a in rng.uniform(0,DUR,900):
    n=int(rng.uniform(0.004,0.02)*SR); k=np.arange(n)/SR
    x=bp(rng.normal(0,1,n),800,6000)*np.exp(-k*300)*rng.uniform(0.2,1); i=int(a*SR); cr[i:i+n]+=x[:max(0,N-i)]
shop=win(0,st('N3')-0.4)+win(st('L3')-0.2,st('N7')-0.5)+win(st('N9')-0.3,st('N11')-0.6)+win(st('N13')-0.4,DUR)
bed(cr*shop,-30)
# wind / outdoor
wind=norm(lp(rng.normal(0,1,N),600))*(0.7+0.3*np.sin(2*np.pi*0.13*t))
out=win(st('N7')-0.5,st('N9')-0.3)+win(st('P3')-0.3,st('L3')-0.2)*0.7+win(st('N11')-0.6,st('N12'))
bed(wind*out,-29)
# flashback: soft autumn air + crickets-ish
fb=win(st('N3')-0.4,st('P3')-0.3)
bed(norm(bp(rng.normal(0,1,N),200,1500))*fb,-38)
# foley
k=np.arange(int(0.25*SR))/SR
thud=norm(lp(rng.normal(0,1,len(k)),400)*np.exp(-k*25))
for a in (st('N3')+1.5,st('N3')+2.6,st('N3')+3.6): add(thud,a,-22)
for a in (st('N7')+0.6,st('N7')+1.5,st('N7')+2.3): add(thud,a,-21); add(norm(bp(rng.normal(0,1,len(k)),1500,6000)*np.exp(-k*40)),a,-32)
k=np.arange(int(0.7*SR))/SR
crack=norm(bp(rng.normal(0,1,len(k)),2000,10000)*np.exp(-k*14))
add(boom(1.6,58,34),st('N9')-0.25,-18); add(crack,st('N9')-0.25,-15); add(crack,st('N9')+0.5,-24)
add(boom(1.4,50,34),st('P1')-0.05,-22)
add(boom(2.2,46,30),st('N10')-0.1,-24)
# door creak / rain drip for girl
k=np.arange(int(1.2*SR))/SR
creak=norm(np.sin(2*np.pi*np.cumsum(220+80*np.sin(2*np.pi*3*k))/SR)*bp(rng.normal(0,1,len(k)),300,2500)*np.sin(np.pi*k/1.2))
add(creak,st('N10')+0.2,-30,pan=0.3)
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
