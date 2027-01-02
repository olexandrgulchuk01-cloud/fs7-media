import numpy as np, wave, subprocess, json
from scipy.signal import butter, sosfilt
SR=48000; R='/home/claude/w_s3e4'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']; N=int(SR*DUR); QT=S['N17c']['t1']+0.6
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
dl=np.interp(t,[0,4,30,50,70,80,DUR],[-29,-31,-31,-30,-28,-26,-34])
bed(drone*db(dl)*.7,0)
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((146.8,0),(174.6,1),(220,2))) *(0.6+0.4*np.sin(2*np.pi*0.06*t))
bed(pad*(win(0,4.0,.1,1)*0.7+win(st('N7'),st('N12'),1,0.6)+win(st('N13'),DUR-1,1,1)*1.2)*db(-37),0)
mel=[(0.3,293.7),(st('N1b')+.4,261.6),(st('N2b'),220),(st('N2c'),196),(st('N3b'),174.6),(st('N5'),233.1),(st('N5c'),261.6),(st('G1'),196),(st('N7b'),220),(st('N8b'),174.6),(st('N8c'),233.1),(st('G2'),196),(st('L2'),220),(st('N11'),261.6),(st('N11')+2.2,293.7),(st('N11b'),349.2),(st('N12b'),155.6),(st('N13'),261.6),(st('N13b')+1.4,293.7),(st('G3'),174.6),(st('N15b'),261.6),(st('N15c')+1,293.7),(st('N16b'),349.2),(st('N17'),196),(st('N17b'),174.6),(QT,146.8)]
for at,f in mel: add(note(f)*0.5,at,-29,pan=-0.2); add(note(f/2)*0.4,at,-31,pan=0.2)
def crunch():
    n=int(0.16*SR); k=np.arange(n)/SR
    return norm(bp(rng.normal(0,1,n),500,5000)*np.exp(-k*28)*(0.6+0.4*rng.random(n)))
wind=norm(lp(rng.normal(0,1,N),420))*(0.7+0.3*np.sin(2*np.pi*0.13*t))
ext=win(st('N12')-.2,st('N13')-.3,.3,.4)+win(st('N17')-.2,DUR-1,.5,.5)*.8
bed(wind*ext,-29)
def clank(f=900):
    k=np.arange(int(0.5*SR))/SR
    return norm((np.sin(2*np.pi*f*k)+0.6*np.sin(2*np.pi*f*2.71*k))*np.exp(-k*14)+bp(rng.normal(0,1,len(k)),1500,6000)*np.exp(-k*60))
crowd=norm(bp(rng.normal(0,1,N),250,1400))*(.55+.45*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*.9*t+1))
bed(crowd*win(0,st('N2')-.2,.1,.4),-37)
boil=norm(bp(rng.normal(0,1,N),180,700))*(.5+.5*np.abs(np.sin(2*np.pi*5.3*t)*np.sin(2*np.pi*3.7*t)))
bed(boil*(win(0,st('N1b')-.1,.1,.3)+win(st('N2'),st('N3')-.2,.3,.3)+.6*win(st('N5c'),st('G1'),.3,.3)),-32)
for j in range(4): add(clank(1400+j*190),st('N2')+1.0+j*.9,-36,pan=.2)
def chime(f): 
    k=np.arange(int(1.6*SR))/SR; return norm(sum(a*np.sin(2*np.pi*f*h*k) for h,a in((1,1),(2.76,.5),(5.4,.25)))*np.exp(-k*3.2))
add(chime(1870),st('N3b')-.02,-27,pan=-.1); add(clank(2600),st('N3b')+.03,-30)
def chop():
    k=np.arange(int(.09*SR))/SR; return norm(np.sin(2*np.pi*210*k)*np.exp(-k*60)+.5*bp(rng.normal(0,1,len(k)),900,5000)*np.exp(-k*90))
for j in range(13): add(chop(),st('N7')+.1+j*.27+rng.uniform(-.02,.02),-28,pan=.1)
def tick(f=2100):
    k=np.arange(int(.05*SR))/SR; return norm(np.sin(2*np.pi*f*k)*np.exp(-k*130)+.4*bp(rng.normal(0,1,len(k)),1500,7000)*np.exp(-k*180))
for j in range(int((st('N17')-st('N16')+1)/.5)): add(tick(2100 if j%2 else 1750),st('N16')-.3+j*.5,-27,pan=-.2)
def paper(l=.5): 
    n=int(l*SR); kk=np.arange(n)/SR; return norm(bp(rng.normal(0,1,n),1500,8000)*np.sin(np.pi*kk/l)*(.5+.5*rng.random(n)))
add(paper(.5),st('N7b')+.4,-32); add(paper(.6),st('N11')-.1,-31); add(paper(.5),st('N13b')+.1,-31); add(paper(.35),st('N15')+.8,-27)
for j in range(9): add(paper(.11),st('N8c')+.5+j*.19,-33,pan=.1)
k=np.arange(int(.2*SR))/SR; add(norm(np.sin(2*np.pi*120*k)*np.exp(-k*30)+.3*bp(rng.normal(0,1,len(k)),200,2000)*np.exp(-k*40)),st('N15')+1.3,-24)
cr=np.zeros(N)
for a in rng.uniform(0,DUR,900):
    n=int(rng.uniform(0.004,0.02)*SR); k=np.arange(n)/SR
    x=bp(rng.normal(0,1,n),800,6000)*np.exp(-k*300)*rng.uniform(0.2,1); i=int(a*SR); cr[i:i+n]+=x[:max(0,N-i)]
shop=win(st('N3'),st('N5c')-.1)+win(st('G1'),st('N7')-.2)+win(st('G2')-.1,st('N11')-.2)+win(st('G3')-.1,st('N15')-.1)+win(st('N16'),st('N17')-.2)+win(QT-.3,DUR-1)
bed(cr*shop,-31)
sh=norm(bp(rng.normal(0,1,N),3000,9000))*(0.5+0.5*np.abs(np.sin(2*np.pi*2.3*t)))
bed(sh*(win(st('N5'),st('G1'),0.3,0.8)+win(st('N17'),DUR-1,0.3,1.0)),-38)
k=np.arange(int(0.18*SR))/SR; hb=norm(np.sin(2*np.pi*48*k)*np.exp(-k*25))
for j in range(5): add(hb,st('N16b')+0.1+j*0.58,-22); add(hb,st('N16b')+0.32+j*0.58,-27)
for j,f in enumerate([1568,2093,2637]): add(note(f,2.5)*0.35,st('N17b')+.3+j*0.18,-31,pan=(j-1)*0.3)
add(boom(1.8,58,34),0.05,-20); add(boom(1.3,50,34),st('N1b')-.05,-23); add(boom(1.3,50,34),st('N2c')-.05,-23); add(boom(1.4,50,32),st('G1')-.05,-22); add(boom(1.2,48,34),st('N12b')+.9,-24); add(boom(1.3,50,32),st('N15b')-.05,-24); add(boom(1.6,50,32),st('N16b')+.9,-21); add(boom(2.2,46,30),st('N17b')-.05,-19); add(boom(2.5,44,30),QT-0.3,-24)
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
