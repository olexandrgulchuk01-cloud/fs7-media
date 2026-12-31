import numpy as np, subprocess, wave, json
SR=48000; R='/home/claude/work'
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-ar',str(SR),R+'/_t.wav'],check=True)
    w=wave.open(R+'/_t.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
def fd(x,ms=15):
    n=int(SR*ms/1000); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x
def squeeze(x,maxgap=0.45,thr=0.012):
    env=np.convolve(np.abs(x),np.ones(480)/480,'same'); quiet=env<thr
    out=[];i=0;n=len(x)
    while i<n:
        j=i
        while j<n and quiet[j]==quiet[i]: j+=1
        if quiet[i] and (j-i)>maxgap*SR and i>0 and j<n:
            k=int(maxgap*SR); out.append(x[i:i+k//2]); out.append(x[j-k//2:j])
        else: out.append(x[i:j])
        i=j
    return np.concatenate(out)
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'/raw/narrator_v2.mp3','-af','atempo=1.06',R+'/raw/nar_fast.wav'],check=True)
A={'nar':load(R+'/raw/nar_fast.wav'),'vch':load(R+'/raw/vchytelka_v2.mp3'),'luk':load(R+'/raw/lukash_v1.mp3'),'tar':load(R+'/raw/taras_v1.mp3')}
ENV={k:np.convolve(np.abs(v),np.ones(960)/960,'same') for k,v in A.items()}
pk=np.percentile(np.abs(A['nar']),99.9)
def lvl(x,g=0.92): return x/np.percentile(np.abs(x),99.9)*pk*g
def snap(k,a,b,lo,hi):
    e=ENV[k]; thr=max(0.006,np.percentile(e,99)*0.04)
    i=int(a*SR); il=int(lo*SR)
    while i>il and e[i]>thr: i-=48
    j=int(b*SR); jh=int(min(hi,len(e)/SR-0.01)*SR)
    while j<jh-1 and e[j]>thr: j+=48
    return max(il,i-int(0.05*SR)), min(jh,j+int(0.08*SR))
L=[('N1','n','nar',0.00,4.66,'Сорок років Ганна Степанівна ставила двійки.',''),
   ('N1b','n','nar',4.98,10.10,'А тепер прийшла дізнатися, хто з учнів її так і не пробачив.',''),
   ('T1','t','vch',0.00,2.24,'Показуй. Я не боюся.','q'),
   ('N2','n','nar',10.68,13.40,'Скло вкрилося дитячими обличчями.',''),
   ('N2b','n','nar',13.64,15.30,'Сотні облич.',''),
   ('N3','n','nar',15.48,18.28,'І всі вони почали гаснути.',''),
   ('N4','n','nar',18.96,23.12,'Лишився тільки один хлопчик. З останньої парти.',''),
   ('T2','t','vch',4.34,6.72,'Тарас... Тарас Мельник.','q'),
   ('L1','l','luk',0.00,4.32,"Ти пам'ятаєш його ім'я. Отже, і він пам'ятає тебе.",'q'),
   ('N5','n','nar',23.54,27.88,"Тисяча дев'ятсот вісімдесят шостий рік. Урок математики.",''),
   ('N6','n','nar',28.88,31.58,"Тарас не розв'язував задачі.",''),
   ('N6b','n','nar',31.76,34.06,'Він малював на берегах зошита.',''),
   ('N7','n','nar',35.06,38.96,'Ганна Степанівна вирвала ці аркуші перед усім класом.',''),
   ('T3','t','vch',8.02,12.16,'Малюнками на хліб не заробиш, Мельник. Сідай. Два.','q'),
   ('N8','n','nar',39.10,40.96,'Клас засміявся.',''),
   ('N8b','n','nar',41.44,45.20,'І Тарас більше ніколи не малював у школі.',''),
   ('L2','l','luk',6.50,10.74,'Ти вирвала не аркуші. Ти вирвала йому крила.','q'),
   ('N9','n','nar',45.82,50.00,'Наступного ранку Ганна Степанівна сіла в перший автобус до міста.',''),
   ('N10','n','nar',50.70,53.52,"На околиці знайшла стару дерев'яну хату.",''),
   ('N10b','n','nar',54.38,56.70,'Усі вікна в дитячих малюнках.',''),
   ('N11','n','nar',56.90,62.20,'Двері відчинив сивий чоловік. І довго дивився на неї.',''),
   ('S1','s','tar',0.00,5.18,'Ганно Степанівно... Я чекав вас сорок років.','q'),
   ('N12','n','nar',62.64,65.52,'Він дістав зі скриньки пожовклі аркуші.',''),
   ('N12b','n','nar',65.64,67.30,'Склеєні. Кожен.',''),
   ('N13','n','nar',67.86,72.20,'На останньому була молода вчителька з бурштиновою брошкою.',''),
   ('N13b','n','nar',72.60,73.34,'Її портрет.',''),
   ('N14','n','nar',74.34,78.86,'А в майстерні тріснуте скло знову ожило.',''),
   ('N14b','n','nar',79.56,84.80,'І Лукаш уперше побачив у ньому не гостя. А себе.',''),
   ('N15','n','nar',85.80,91.04,'Одне слово вчителя часом живе довше за все, чого він навчив.',''),
   ('N16','n','nar',91.76,96.00,'Чиє слово з дитинства досі звучить у тобі?','')]
# neighbour limits per source
bounds={}
for k in A:
    items=sorted([(a,b,i) for i,(id_,w,kk,a,b,_,_) in enumerate(L) if kk==k])
    for j,(a,b,i) in enumerate(items):
        lo=(items[j-1][1]+a)/2 if j>0 else 0.0
        hi=(b+items[j+1][0])/2 if j+1<len(items) else 999
        bounds[i]=(lo,hi)
GAP=0.2
EXTRA={'N1b':0.2,'T1':0.4,'N2b':0.1,'N3':0.2,'N4':0.3,'T2':0.5,'L1':0.6,'N6b':0.2,'N7':0.1,'T3':0.5,'N8b':0.4,'L2':0.8,'N10b':0.2,'N11':0.3,'S1':0.6,'N12b':0.3,'N13':0.15,'N13b':0.7,'N14':0.2,'N14b':0.9,'N15':0.4}
t=0.2; pieces=[]; sent=[]
for i,(id_,who,k,a,b,txt,st) in enumerate(L):
    lo,hi=bounds[i]; sc=(1/1.06 if k=='nar' else 1.0); ia,ib=snap(k,a*sc,b*sc,lo*sc,hi*sc)
    seg=A[k][ia:ib]
    seg=squeeze(seg,0.32 if who=='n' else 0.4)
    seg=fd(seg); seg=seg if who=='n' else lvl(seg,0.92)
    pieces.append((seg,t)); sent.append(dict(id=id_,who=who,text=txt,style=st,t0=round(t,3),t1=round(t+len(seg)/SR,3)))
    t+=len(seg)/SR+GAP+0.65*EXTRA.get(id_,0)
DUR=t+2.8
N=int(DUR*SR); out=np.zeros(N)
for seg,at in pieces: i=int(at*SR); out[i:i+len(seg)]+=seg[:N-i]
np.save(R+'/dialog.npy',out)
with wave.open(R+'/dialog.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
json.dump({'sent':sent,'dur':round(DUR,2)},open(R+'/sent.json','w'),ensure_ascii=False,indent=0)
for s in sent: print(s['id'],s['t0'],s['t1'],s['text'])
print('DUR',DUR)
