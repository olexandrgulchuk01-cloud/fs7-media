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
A={'nar':load(R+'/raw/narrator_v1_s50_sim75_v4.mp3'),'luk':load(R+'/raw/lukash_v1_s50_sim75_v4.mp3'),'pet':load(R+'/raw/petro_v1_s50_sim75_v4.mp3')}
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
L=[('N1','n','nar',0.00,3.90,'Петро продав батьківську хату, поки брат був на заробітках.',''),
   ('N1b','n','nar',4.46,6.20,'Гроші лишив собі.',''),
   ('N2','n','nar',7.16,10.20,'Через рік він приніс склярові шибку з тієї хати.',''),
   ('N2b','n','nar',10.86,12.25,'Єдине, що забрав.',''),
   ('L1','l','luk',0.00,3.60,'Вставлю в раму. Тільки в дзеркало не дивись.','q'),
   ('N3','n','nar',12.82,14.60,'Але Петро вже дивився.',''),
   ('N4','n','nar',15.30,17.30,'У склі — нічний автобус.',''),
   ('N4b','n','nar',17.96,19.70,'Біля вікна — брат.',''),
   ('P1','p','pet',0.00,0.90,'Іване...','q'),
   ('N5','n','nar',20.68,23.50,'Два роки тому вони посварилися по телефону.',''),
   ('P2','p','pet',2.22,4.30,'Поїхав — то й хата не твоя!','q'),
   ('N6','n','nar',24.12,26.90,'Іван промовчав. І більше не дзвонив.',''),
   ('N6b','n','nar',27.50,29.45,'Петро вирішив — забув.',''),
   ('N7','n','nar',30.34,34.70,'А в склі Іван рахував гроші. Купюра до купюри.',''),
   ('N7b','n','nar',35.34,38.40,'На конверті — «Петрові. На дах».',''),
   ('P3','p','pet',4.80,7.30,'Він їхав додому...','q'),
   ('L2','l','luk',4.82,9.20,'Усі їдуть додому. Не всі знаходять, куди.','q'),
   ('N8','n','nar',39.50,41.60,'Автобус зупинився біля їхнього села.',''),
   ('N8b','n','nar',42.16,43.55,'Іван пішов до хати.',''),
   ('N8c','n','nar',44.16,46.10,'На воротах — чужий замок.',''),
   ('N9','n','nar',46.88,49.70,'Він постояв. Вкинув конверт у скриньку.',''),
   ('N9b','n','nar',50.18,51.45,'І пішов на трасу.',''),
   ('N10','n','nar',52.26,56.10,'Петро згадав: новий господар віддав йому якийсь конверт.',''),
   ('N10b','n','nar',56.68,57.70,'Він його не відкрив.',''),
   ('N10c','n','nar',58.20,59.75,'Досі носить у куртці.',''),
   ('N11','n','nar',60.42,62.60,'Усередині — гроші на дах.',''),
   ('N11b','n','nar',63.20,65.20,'І номер телефону. Новий.',''),
   ('N12','n','nar',65.94,67.00,'Петро набрав.',''),
   ('N12b','n','nar',67.48,69.60,'У склі в Івана засвітився телефон.',''),
   ('N13','n','nar',70.18,74.55,'А за Івановим плечем, на сидінні позаду, сиділа дівчинка.',''),
   ('N13b','n','nar',75.28,76.50,'У червоному пальті.','')]
bounds={}
for k in A:
    items=sorted([(a,b,i) for i,(id_,w,kk,a,b,_,_) in enumerate(L) if kk==k])
    for j,(a,b,i) in enumerate(items):
        lo=(items[j-1][1]+a)/2 if j>0 else 0.0
        hi=(b+items[j+1][0])/2 if j+1<len(items) else 999
        bounds[i]=(lo,hi)
GAP=0.12
EXTRA={'N1b':0.5,'N2b':0.3,'L1':0.5,'N3':0.3,'N4b':0.5,'P1':0.8,'P2':0.9,'N6b':0.6,'N7b':0.6,'P3':0.7,'L2':0.8,'N8c':0.5,'N9b':0.7,'N10c':0.6,'N11b':0.7,'N12':0.9,'N12b':0.8}
t=0.06; pieces=[]; sent=[]
for i,(id_,who,k,a,b,txt,st) in enumerate(L):
    lo,hi=bounds[i]; ia,ib=snap(k,a,b,lo,hi)
    seg=A[k][ia:ib]
    seg=squeeze(seg,0.32 if who=='n' else 0.4)
    seg=fd(seg); seg=seg if who=='n' else lvl(seg,0.92)
    pieces.append((seg,t)); sent.append(dict(id=id_,who=who,text=txt,style=st,t0=round(t,3),t1=round(t+len(seg)/SR,3)))
    t+=len(seg)/SR+GAP+0.40*EXTRA.get(id_,0)
DUR=t+4.0
N=int(DUR*SR); out=np.zeros(N)
for seg,at in pieces: i=int(at*SR); out[i:i+len(seg)]+=seg[:N-i]
np.save(R+'/dialog.npy',out)
with wave.open(R+'/dialog.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
json.dump({'sent':sent,'dur':round(DUR,2)},open(R+'/sent.json','w'),ensure_ascii=False,indent=0)
for s in sent: print(s['id'],s['t0'],s['t1'],s['text'])
print('DUR',DUR)
