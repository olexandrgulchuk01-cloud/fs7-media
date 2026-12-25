import numpy as np, subprocess, wave, json, re
SR=48000; R='/home/claude/work'
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-ar',str(SR),R+'/_t.wav'],check=True)
    w=wave.open(R+'/_t.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
def fd(x,ms=15):
    n=int(SR*ms/1000); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x
def squeeze(x,maxgap=0.45,thr=0.012):
    # shorten internal silences longer than maxgap
    env=np.convolve(np.abs(x),np.ones(480)/480,'same'); quiet=env<thr
    out=[];i=0;n=len(x)
    while i<n:
        if quiet[i]:
            j=i
            while j<n and quiet[j]: j+=1
            L=j-i
            if L>maxgap*SR and i>0 and j<n:
                k=int(maxgap*SR); out.append(x[i:i+k//2]); out.append(x[j-k//2:j])
            else: out.append(x[i:j])
            i=j
        else:
            j=i
            while j<n and not quiet[j]: j+=1
            out.append(x[i:j]); i=j
    return np.concatenate(out)
A={k:load(R+f'/raw/{k}.mp3') for k in ['nar_a','nar_b','luk_a','luk_b','zak_a','vir_a','vch_a']}
pk=np.percentile(np.abs(A['nar_a']),99.9)
def lvl(x,g=0.92): return x/np.percentile(np.abs(x),99.9)*pk*g
def cut(k,a,b,g=1.0,sq=True):
    a=max(0,a-0.04); b=b+0.06
    x=A[k][int(a*SR):int(min(b,len(A[k])/SR)*SR)]
    if sq: x=squeeze(x)
    x=fd(x); return lvl(x,0.92*g) if not k.startswith('nar') else (x if k=='nar_a' else lvl(x,1.0))
L=[('N1','n','nar_a',0.0,4.11,'Захар заплатив, щоб побачити всіх своїх ворогів.',''),
   ('N2','n','nar_a',4.60,6.91,'Скло наповнилося обличчями.',''),
   ('N2b','n','nar_a',7.92,11.10,'І почало гаснути — одне за одним.',''),
   ('N3','n','nar_a',12.19,13.65,'Лишилося тільки одне.',''),
   ('N3b','n','nar_a',14.21,15.75,'Його дружина Віра.',''),
   ('Z1','z','zak_a',0.0,0.81,'Віра?..','q'),
   ('Z1b','z','zak_a',2.03,4.69,'Вона ж мені щоранку каву варить.','q'),
   ('L1','l','luk_a',0.0,1.59,'Пів міста тобі заздрить.','q'),
   ('L1b','l','luk_b',2.15,4.56,'Ненавидить тільки та, що поруч.','q'),
   ('N4','n','nar_a',17.25,21.46,'Двадцять років тому Віра мала маленьку квіткову крамницю на розі.',''),
   ('N5','n','nar_a',21.82,25.19,'Захар купив усю вулицю під свій торговий центр.',''),
   ('N5b','n','nar_a',25.72,26.90,'І крамницю теж.',''),
   ('Z2','z','zak_a',6.17,8.99,'Твої квіточки — це не бізнес.','q'),
   ('Z2b','z','zak_a',9.35,10.25,'Відпочивай.','q'),
   ('N6','n','nar_a',27.89,29.12,'Віра всміхнулася.',''),
   ('N6b','n','nar_a',29.95,32.30,'І більше ніколи не говорила про квіти.',''),
   ('N7','n','nar_a',32.76,36.27,'Тільки щоранку ставила на його стіл свіжий букет.',''),
   ('N7b','n','nar_a',36.91,38.46,'Із чужої крамниці.',''),
   ('L2','l','luk_a',5.46,9.56,'Найтихіша ненависть — у тих, хто ніколи не сперечається.','q'),
   ('N8','n','nar_a',39.86,43.79,'Того вечора Захар уперше за багато років пішов додому пішки.',''),
   ('N9','n','nar_a',44.75,46.47,'Віра стояла біля вікна.',''),
   ('N10','n','nar_a',47.02,49.87,'Він мовчки поклав перед нею ключі.',''),
   ('Z3','z','zak_a',11.87,13.15,'Крамниця на розі.','q'),
   ('Z3b','z','zak_a',14.10,16.45,'Я викупив її назад.','q'),
   ('V1','v','vir_a',0.0,1.78,'Ти знову вирішив за мене...','q'),
   ('V1b','v','vir_a',3.32,4.05,'Захаре.','q'),
   ('N11','n','nar_a',51.07,53.38,'Ключі так і лишилися лежати на столі.',''),
   ('N12','n','nar_a',54.60,58.85,'А в тріснутому склі обличчя Віри не зникло.',''),
   ('N13','n','nar_b',61.80,66.37,'На порозі майстерні вже стояла сива вчителька в старому пальті.',''),
   ('T1','t','vch_a',0.0,2.58,'Сорок років я ставила двійки.','q'),
   ('T2','t','vch_a',3.24,5.41,'Покажи, хто з учнів мене не пробачив.','q'),
   ('N14','n','nar_a',65.55,67.58,'Іноді ми даруємо людям усе.',''),
   ('N14b','n','nar_a',68.34,70.48,'Крім права вибрати самим.',''),
   ('N15','n','nar_a',71.98,75.85,'Кому ти досі все вирішуєш — «для їхнього ж добра»?','')]
GAP={'default':0.30}
EXTRA={'N2b':0.15,'N3b':0.25,'Z1b':0.3,'L1b':0.7,'N5b':0.2,'Z2b':0.5,'N6b':0.1,'N7b':0.3,'L2':0.8,'N10':0.2,'Z3b':0.4,'V1b':0.8,'N11':0.3,'N12':0.5,'N13':0.2,'T2':0.9,'N14':0.15,'N14b':0.5}
t=0.25; pieces=[]; sent=[]
for i,(id_,who,k,a,b,txt,st) in enumerate(L):
    seg=cut(k,a,b, g=1.0, sq=(who!='n'))
    pieces.append((seg,t)); sent.append(dict(id=id_,who=who,text=txt,style=st,t0=round(t,3),t1=round(t+len(seg)/SR,3)))
    t+=len(seg)/SR+GAP['default']+EXTRA.get(id_,0)
DUR=t+3.0
N=int(DUR*SR); out=np.zeros(N)
for seg,at in pieces: i=int(at*SR); out[i:i+len(seg)]+=seg[:N-i]
np.save(R+'/dialog.npy',out)
json.dump({'sent':sent,'dur':round(DUR,2)},open(R+'/sent.json','w'),ensure_ascii=False,indent=0)
for s in sent: print(s['id'],s['t0'],s['t1'],s['text'])
print('DUR',DUR)
