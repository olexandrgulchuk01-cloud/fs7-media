import numpy as np, wave, subprocess, json
from scipy.signal import butter, sosfilt
SR=48000; R='/home/claude/work'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']; N=int(SR*DUR)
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
dl=np.interp(t,[0,4,20,40,55,70,85,95,105,DUR],[-29,-31,-30,-31,-30,-31,-29,-27,-27,-40])
bed(drone*db(dl)*.7,0)
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((146.8,0),(174.6,1),(220,2))) *(0.6+0.4*np.sin(2*np.pi*0.06*t))
bed(pad*(win(0,4.0,.1,1)*0.7+win(st('N3'),st('N7'),1,0.6)+win(st('Y1'),st('N14'),1,0.6)*1.2+win(st('N15'),DUR-3,1,2)*1.1)*db(-37),0)
mel=[(0.3,293.7),(st('M1'),233.1),(st('N3'),220),(st('N3b'),261.6),(st('N4'),220),(st('B1'),174.6),(st('N6b'),196),(st('M2'),233.1),(st('N8'),196),(st('Y1'),261.6),(st('N12b'),349.2),(st('Y2'),293.7),(st('N13'),261.6),(st('N14b'),233.1),(st('N15'),220),(st('N16'),196),(st('N16')+3.0,174.6)]
for at,f in mel: add(note(f)*0.5,at,-29,pan=-0.2); add(note(f/2)*0.4,at,-31,pan=0.2)
# furnace crackle in the workshop
cr=np.zeros(N)
for a in rng.uniform(0,DUR,900):
    n=int(rng.uniform(0.004,0.02)*SR); k=np.arange(n)/SR
    x=bp(rng.normal(0,1,n),800,6000)*np.exp(-k*300)*rng.uniform(0.2,1); i=int(a*SR); cr[i:i+n]+=x[:max(0,N-i)]
shop=win(0,st('N3')-0.4)+win(st('N7')-0.4,st('N8')-0.5)+win(st('N14')-0.4,DUR)
bed(cr*shop,-30)
# glass shimmer when the reflection speaks
sh=norm(bp(rng.normal(0,1,N),3000,9000))*(0.5+0.5*np.abs(np.sin(2*np.pi*2.3*t)))
bed(sh*(win(st('N1'),st('N2b'),0.3,1.0)+win(st('M1'),st('M1')+3.2,0.2,0.8)+win(st('M2'),st('M2')+4.6,0.2,0.8)),-38)
# summer evening: birds (chirps) + warm air
for a in rng.uniform(st('N3'),st('N4'),14):
    k=np.arange(int(0.09*SR))/SR; f0=rng.uniform(2800,4200)
    add(np.sin(2*np.pi*np.cumsum(f0+900*np.sin(2*np.pi*18*k))/SR)*np.sin(np.pi*k/0.09),a,-38,pan=rng.uniform(-.7,.7))
# night river on the bridge
river=norm(bp(rng.normal(0,1,N),200,2500))*(0.8+0.2*np.sin(2*np.pi*0.3*t))
bed(river*(win(st('N4'),st('N5')-0.2,0.5,0.5)+win(st('N6'),st('N7')-0.4,0.5,0.4)),-33)
# crickets at night
cri=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*28*t)>0.6)*(np.sin(2*np.pi*1.2*t)>0)
bed(cri*(win(st('N4'),st('N5')-0.2,0.5,0.5)+win(st('N6'),st('N6b'),0.5,0.4)),-44)
# village murmur
bed(norm(bp(rng.normal(0,1,N),250,1800))*win(st('N5'),st('N6')-0.2,0.4,0.4),-39)
# chest lid creak
k=np.arange(int(1.2*SR))/SR
creak=norm(np.sin(2*np.pi*np.cumsum(220+80*np.sin(2*np.pi*3*k))/SR)*bp(rng.normal(0,1,len(k)),300,2500)*np.sin(np.pi*k/1.2))
add(creak,st('N7')-0.3,-29,pan=-0.2)
# winter: wind + steps
wind=norm(lp(rng.normal(0,1,N),500))*(0.7+0.3*np.sin(2*np.pi*0.15*t))
bed(wind*win(st('N8')-0.3,st('Y1'),0.5,0.8),-31)
k=np.arange(int(0.22*SR))/SR
step=norm(bp(rng.normal(0,1,len(k)),200,3000)*np.exp(-k*22))
for j in range(6): add(step,st('N9')+0.2+j*0.55,-31,pan=(-0.15 if j%2 else 0.15))
# knock + door
k=np.arange(int(0.12*SR))/SR; knock=norm(bp(rng.normal(0,1,len(k)),120,1200)*np.exp(-k*40))
for j in range(3): add(knock,st('N10')-0.05+j*0.32,-24,pan=0.2)
add(creak,st('N10')+1.4,-29,pan=0.3)
bed(norm(lp(rng.normal(0,1,N),300))*win(st('Y1')-0.2,st('N14')-0.4,0.4,0.6),-42)
# glass heals: bright chimes
for j,f in enumerate([1568,2093,2637,3136]):
    add(note(f,2.5)*0.4,st('N14')+1.6+j*0.18,-30,pan=(j-1.5)*0.3)
k=np.arange(int(0.7*SR))/SR
crack=norm(bp(rng.normal(0,1,len(k)),2000,10000)*np.exp(-k*14))
add(boom(1.8,58,34),0.05,-20)
add(boom(1.4,52,34),st('M1')-0.05,-22); add(crack,st('M1')-0.02,-26)
add(boom(1.2,48,34),st('B1')+0.0,-26)
add(boom(1.4,50,32),st('M2')-0.05,-23)
add(boom(2.2,46,30),st('N14b')+1.8,-21)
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
