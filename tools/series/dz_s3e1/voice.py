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
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'/raw/narrator_v2.mp3','-af','atempo=1.04',R+'/raw/nar_fast.wav'],check=True)
A={'nar':load(R+'/raw/nar_fast.wav'),'luk':load(R+'/raw/lukash_v1.mp3'),'han':load(R+'/raw/hanna_v1.mp3'),'cho':load(R+'/raw/cholovik_v1.mp3')}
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
L=[('N1','n','nar',0.00,3.18,'Тридцять років вона шукала доньку.',''),
   ('N1b','n','nar',3.42,7.22,'А знайшла — у дзеркалі старого скляра.',''),
   ('H1','h','han',0.00,3.32,'Покажіть мені її. Хоч на хвилину.','q'),
   ('N2','n','nar',8.06,9.32,'Лукаш мовчав.',''),
   ('N3','n','nar',9.90,13.30,'Третю ніч у його склі стояла незнайома дівчинка.',''),
   ('N3b','n','nar',13.30,17.70,'У темно-червоному пальті. У білій плетеній хустці.',''),
   ('L1','l','luk',0.00,3.00,'Я думав, це мені за мої гріхи.','q'),
   ('N4','n','nar',18.80,20.42,'Ганна підійшла до дзеркала.',''),
   ('N4b','n','nar',20.42,23.46,'І впустила хустку на підлогу.',''),
   ('H2','h','han',4.88,5.64,'Оленко...','q'),
   ('N5','n','nar',23.72,27.56,'Ярмарок у місті. Каруселі, сніг, гармошка.',''),
   ('N5b','n','nar',27.56,31.82,'Ганна відпустила маленьку руку на одну мить — купити калач.',''),
   ('N6','n','nar',32.64,36.44,'Коли обернулася, червоного пальта в натовпі вже не було.',''),
   ('N7','n','nar',37.40,39.96,'Міліція, оголошення, ворожки.',''),
   ('N7b','n','nar',40.66,42.64,'Чоловік пішов через рік.',''),
   ('C1','c','cho',0.00,1.88,'Ти її не вберегла.','q'),
   ('N8','n','nar',43.18,46.62,'Тридцять років вона ставила на стіл зайву тарілку.',''),
   ('N9','n','nar',47.22,50.46,'А тепер донька дивилася на неї зі скла.',''),
   ('N9b','n','nar',50.66,52.72,'Така сама. Восьмирічна.',''),
   ('H3','h','han',6.82,8.70,'Чому ти не виросла, сонечко?','q'),
   ('L2','l','luk',4.42,10.14,'Скло показує не обличчя. Воно показує, де людина лишилася у твоєму серці.','q'),
   ('H4','h','han',9.96,12.84,'Тоді вона й досі там. На ярмарку.','q'),
   ('N10','n','nar',53.58,55.76,'Ганна притулила долоню до скла.',''),
   ('N10b','n','nar',55.76,59.14,'І дівчинка з того боку притулила свою.',''),
   ('N11','n','nar',60.10,62.86,'Скло вкрилося інеєм. Зсередини.',''),
   ('N12','n','nar',63.74,68.06,'Маленький палець повільно вивів літери. Як у першому класі.',''),
   ('N13','n','nar',68.76,70.50,'«Я не загубилася».',''),
   ('L3','l','luk',11.38,14.28,'Вона не загубилася. Її забрали.','q'),
   ('N14','n','nar',71.28,73.52,'Під написом проступила адреса.',''),
   ('N14b','n','nar',74.04,77.24,'Рідне село Ганни. Будинок через дорогу.',''),
   ('H5','h','han',13.82,15.24,'Там жила моя сестра...','q')]
# neighbour limits per source
bounds={}
for k in A:
    items=sorted([(a,b,i) for i,(id_,w,kk,a,b,_,_) in enumerate(L) if kk==k])
    for j,(a,b,i) in enumerate(items):
        lo=(items[j-1][1]+a)/2 if j>0 else 0.0
        hi=(b+items[j+1][0])/2 if j+1<len(items) else 999
        bounds[i]=(lo,hi)
GAP=0.2
EXTRA={'N1b':0.3,'H1':0.5,'N2':0.2,'N3b':0.3,'L1':0.6,'N4b':0.3,'H2':0.9,'N5b':0.2,'N6':0.4,'N7b':0.1,'C1':0.8,'N8':0.4,'N9b':0.3,'H3':0.4,'L2':0.5,'H4':0.8,'N10b':0.4,'N11':0.4,'N12':0.4,'N13':0.6,'L3':0.6,'N14':0.2,'N14b':0.6}
t=0.0; pieces=[]; sent=[]
for i,(id_,who,k,a,b,txt,st) in enumerate(L):
    lo,hi=bounds[i]; sc=(1/1.04 if k=='nar' else 1.0); ia,ib=snap(k,a*sc,b*sc,lo*sc,hi*sc)
    seg=A[k][ia:ib]
    seg=squeeze(seg,0.32 if who=='n' else 0.4)
    seg=fd(seg); seg=seg if who=='n' else lvl(seg,0.92)
    pieces.append((seg,t)); sent.append(dict(id=id_,who=who,text=txt,style=st,t0=round(t,3),t1=round(t+len(seg)/SR,3)))
    t+=len(seg)/SR+GAP+0.65*EXTRA.get(id_,0)
DUR=t+5.6
N=int(DUR*SR); out=np.zeros(N)
for seg,at in pieces: i=int(at*SR); out[i:i+len(seg)]+=seg[:N-i]
np.save(R+'/dialog.npy',out)
with wave.open(R+'/dialog.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
json.dump({'sent':sent,'dur':round(DUR,2)},open(R+'/sent.json','w'),ensure_ascii=False,indent=0)
for s in sent: print(s['id'],s['t0'],s['t1'],s['text'])
print('DUR',DUR)
