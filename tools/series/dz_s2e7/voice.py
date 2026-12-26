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
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'/raw/narrator_v1.mp3','-af','atempo=1.06',R+'/raw/nar_fast.wav'],check=True)
A={'nar':load(R+'/raw/nar_fast.wav'),'luk':load(R+'/raw/lukash_v1.mp3'),'mol':load(R+'/raw/molodyi_fx.wav'),'bat':load(R+'/raw/batko_v2.mp3'),'yar':load(R+'/raw/yaryna_v2.mp3')}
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
L=[('N1','n','nar',0.00,3.40,'Відображення Лукаша не повторило його руху.',''),
   ('N2','n','nar',4.00,8.70,'Із тріснутого скла на нього дивився хлопець років двадцяти.',''),
   ('N2b','n','nar',9.44,12.40,'Він сам. Молодий.',''),
   ('L1','l','luk',0.00,2.24,'Ти?.. Чого ти хочеш?','q'),
   ('M1','m','mol',0.00,2.80,'Хочу знати, чому ти мене зрадив.','q'),
   ('N3','n','nar',13.30,16.75,'Того літа молодий скляр видув для Ярини намисто.',''),
   ('N3b','n','nar',17.06,18.62,'Синє, як її очі.',''),
   ('N4','n','nar',18.93,24.00,'Вони домовилися зустрітися вночі на мосту. І втекти разом.',''),
   ('N5','n','nar',24.67,27.82,'Але її батько перестрів Лукаша посеред села.',''),
   ('B1','b','bat',0.00,5.40,'Скляр? Голодранець. Не підходь до моєї доньки.','q'),
   ('N6','n','nar',28.43,30.55,'Лукаш не прийшов на міст.',''),
   ('N6b','n','nar',31.16,32.95,'Ярина стояла там до світанку.',''),
   ('N7','n','nar',33.23,37.25,'А намисто пролежало в скрині сорок років.',''),
   ('M2','m','mol',4.80,9.25,'Ти показуєш людям правду. А свою сховав під полотно.','q'),
   ('N8','n','nar',38.21,42.03,'Того ж ранку Лукаш уперше за багато років вийшов за ворота.',''),
   ('N9','n','nar',42.49,45.89,'Через засніжений перевал. До сусіднього села.',''),
   ('N10','n','nar',46.27,49.82,'На стук відчинила сива жінка в синій хустці.',''),
   ('N11','n','nar',50.26,52.87,'Вона довго дивилася на скриньку в його руках.',''),
   ('Y1','y','yar',0.00,2.76,'Синє... Ти таки його доробив.','q'),
   ('L2','l','luk',3.76,7.55,'Пробач. Я злякався не твого батька. Себе.','q'),
   ('N12','n','nar',53.32,55.32,'Ярина розстебнула комір.',''),
   ('N12b','n','nar',55.55,58.79,'На шиї висіла одна синя намистина.',''),
   ('Y2','y','yar',4.16,7.81,'Першу ти дав мені ще тоді. Я чекала решту.','q'),
   ('N13','n','nar',59.35,64.00,'Вона взяла його руки у свої. Холодні, у шрамах від скла.',''),
   ('N14','n','nar',64.42,68.04,'Коли Лукаш повернувся, тріщини на дзеркалі вже не було.',''),
   ('N14b','n','nar',68.83,74.81,'А з цілого скла на нього дивилася дівчинка, якої він ніколи не бачив.',''),
   ('N15','n','nar',75.79,79.64,'Найдовше нас ненавидить не той, кого ми скривдили.',''),
   ('N15b','n','nar',80.34,84.19,'А той, ким ми не наважилися стати.',''),
   ('N16','n','nar',85.26,89.07,'Ким ти міг стати, якби тоді не злякався?','')]
# neighbour limits per source
bounds={}
for k in A:
    items=sorted([(a,b,i) for i,(id_,w,kk,a,b,_,_) in enumerate(L) if kk==k])
    for j,(a,b,i) in enumerate(items):
        lo=(items[j-1][1]+a)/2 if j>0 else 0.0
        hi=(b+items[j+1][0])/2 if j+1<len(items) else 999
        bounds[i]=(lo,hi)
GAP=0.2
EXTRA={'N1':0.3,'N2b':0.3,'L1':0.3,'M1':0.7,'N3b':0.2,'N4':0.3,'N5':0.1,'B1':0.6,'N6b':0.2,'N7':0.3,'M2':0.9,'N9':0.2,'N10':0.1,'N11':0.2,'Y1':0.3,'L2':0.4,'N12b':0.2,'Y2':0.6,'N13':0.9,'N14':0.2,'N14b':0.9,'N15':0.2,'N15b':0.6}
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
