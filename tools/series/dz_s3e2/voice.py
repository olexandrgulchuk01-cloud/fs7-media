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
A={'nar':load(R+'/raw/narrator_v1_s50_sim75_v4.mp3'),'luk':load(R+'/raw/lukash_v2_s50_sim75_v4.mp3'),'vir':load(R+'/raw/vira_v1_s50_sim75_v4.mp3')}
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
L=[('N1','n','nar',0.00,4.32,"П'ятнадцять років Віра носила листи всьому селу.",''),
   ('N1b','n','nar',4.48,6.34,'Собі — жодного.',''),
   ('N2','n','nar',7.76,10.84,'Того ранку в її сумці був лист для скляра.',''),
   ('L1','l','luk',0.00,2.80,'Поклади на стіл. І не дивись у дзеркало.','q'),
   ('N3','n','nar',11.98,13.98,'Але вона вже дивилася в дзеркало.',''),
   ('N3b','n','nar',15.00,19.00,'У склі — чужа кухня. Молода жінка пише лист.',''),
   ('V1','v','vir',0.32,1.22,'Марічко...','q'),
   ('N4','n','nar',20.20,24.72,"Донька пішла з дому п'ятнадцять років тому. Після однієї сварки.",''),
   ('V2','v','vir',2.76,4.17,'Підеш — не вертайся!','q'),
   ('N5','n','nar',25.86,31.64,'Відтоді Віра й влаштувалася на пошту. Щоб першою побачити її почерк.',''),
   ('N5b','n','nar',31.80,33.10,'Почерку не було.',''),
   ('N6','n','nar',34.30,38.42,'А в склі Марічка заклеїла конверт. І поклала в шухляду.',''),
   ('N7','n','nar',39.50,44.50,'Шухляда була повна. Сотні конвертів. На кожному — «Мамі».',''),
   ('V3','v','vir',5.36,6.80,'Чому ти не надсилала?','q'),
   ('L2','l','luk',3.89,8.70,'Бо ти сказала — не вертайся. А лист — це теж повернення.','q'),
   ('N8','n','nar',45.62,48.52,'Марічка підвела голову. Наче почула.',''),
   ('N8b','n','nar',49.18,52.64,'І вивела на конверті зворотну адресу.',''),
   ('N9','n','nar',53.04,54.90,'Віра впізнала вулицю.',''),
   ('V4','v','vir',7.82,9.70,'Це ж... мій маршрут.','q'),
   ('N10','n','nar',55.10,57.78,'Щоранку вона кидала туди газету.',''),
   ('N10b','n','nar',58.66,62.34,'На скриньці — чуже прізвище. Чоловікове.',''),
   ('N11','n','nar',63.18,66.64,"П'ятнадцять років вона не підводила очей на те вікно.",''),
   ('N12','n','nar',67.62,72.76,"А за Маріччиним плечем на мить з'явилася дівчинка. У червоному пальті.",'')]
bounds={}
for k in A:
    items=sorted([(a,b,i) for i,(id_,w,kk,a,b,_,_) in enumerate(L) if kk==k])
    for j,(a,b,i) in enumerate(items):
        lo=(items[j-1][1]+a)/2 if j>0 else 0.0
        hi=(b+items[j+1][0])/2 if j+1<len(items) else 999
        bounds[i]=(lo,hi)
GAP=0.12
EXTRA={'N1b':0.4,'N2':0.2,'L1':0.5,'N3':0.2,'N3b':0.4,'V1':0.8,'N4':0.2,'V2':0.9,'N5':0.2,'N5b':0.6,'N6':0.4,'N7':0.5,'V3':0.5,'L2':0.8,'N8':0.2,'N8b':0.5,'N9':0.3,'V4':0.8,'N10':0.2,'N10b':0.5,'N11':0.7}
t=0.0; pieces=[]; sent=[]
for i,(id_,who,k,a,b,txt,st) in enumerate(L):
    lo,hi=bounds[i]; ia,ib=snap(k,a,b,lo,hi)
    seg=A[k][ia:ib]
    seg=squeeze(seg,0.32 if who=='n' else 0.4)
    seg=fd(seg); seg=seg if who=='n' else lvl(seg,0.92)
    pieces.append((seg,t)); sent.append(dict(id=id_,who=who,text=txt,style=st,t0=round(t,3),t1=round(t+len(seg)/SR,3)))
    t+=len(seg)/SR+GAP+0.40*EXTRA.get(id_,0)
DUR=t+4.6
N=int(DUR*SR); out=np.zeros(N)
for seg,at in pieces: i=int(at*SR); out[i:i+len(seg)]+=seg[:N-i]
np.save(R+'/dialog.npy',out)
with wave.open(R+'/dialog.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
json.dump({'sent':sent,'dur':round(DUR,2)},open(R+'/sent.json','w'),ensure_ascii=False,indent=0)
for s in sent: print(s['id'],s['t0'],s['t1'],s['text'])
print('DUR',DUR)
