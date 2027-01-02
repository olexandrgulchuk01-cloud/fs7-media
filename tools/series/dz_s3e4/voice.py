import numpy as np, subprocess, wave, json
SR=48000; R='/home/claude/w_s3e4'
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
A={'nar':load(R+'/raw/narrator_v1_s50_sim75_v4.mp3'),'luk':load(R+'/raw/lukash_v1_s50_sim75_v4.mp3'),'hal':load(R+'/raw/halyna_v1_s50_sim75_v4.mp3')}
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
L=[('N1', 'n', 'nar', 0, 3.6, 'Сорок років Галина готувала на чужих весіллях.', ''), ('N1b', 'n', 'nar', 4.3, 7.22, 'На весілля власної доньки вона не прийшла.', ''), ('N2', 'n', 'nar', 8.3, 11.7, 'Того дня вона варила холодець на триста гостей.', ''), ('N2b', 'n', 'nar', 12.28, 12.98, 'За борги.', ''), ('N2c', 'n', 'nar', 13.65, 15.24, 'Донька не пробачила.', ''), ('N3', 'n', 'nar', 16.46, 20.88, 'Через дванадцять років Галина принесла склярові кришталеву салатницю.', ''), ('N3b', 'n', 'nar', 21.28, 22.0, 'Тріснуту.', ''), ('L1', 'l', 'luk', 0, 3.14, 'Кришталь не клеять. Його переплавляють.', 'q'), ('N5', 'n', 'nar', 23.04, 25.54, 'Але Галина вже дивилася в дзеркало.', ''), ('N5b', 'n', 'nar', 26.1, 28.02, 'У склі — чужа кухня.', ''), ('N5c', 'n', 'nar', 28.42, 30.9, 'Біля плити — її донька, Оля.', ''), ('G1', 'p', 'hal', 0, 0.7, 'Олю...', 'q'), ('N7', 'n', 'nar', 31.74, 35.22, 'Оля кришила цибулю. Дрібно, як мати вчила.', ''), ('N7b', 'n', 'nar', 36.0, 38.66, 'Поруч лежав зошит. Материним почерком.', ''), ('N8', 'n', 'nar', 39.54, 41.9, 'Онука спитала, чи прийде бабуся.', ''), ('N8b', 'n', 'nar', 42.58, 44.22, 'Оля довго мовчала.', ''), ('N8c', 'n', 'nar', 44.7, 46.78, 'А потім дописала в зошит рядок.', ''), ('G2', 'p', 'hal', 2.1, 3.7, 'Що вона пише?', 'q'), ('L2', 'l', 'luk', 3.9, 7.34, 'Те, що ви обидві не встигли сказати.', 'q'), ('N11', 'n', 'nar', 47.75, 51.85, '«Мамо, холодець у тебе завжди виходив. У мене — ні.', 'q'), ('N11b', 'n', 'nar', 52.25, 53.6, 'Приїдь, навчи».', 'q'), ('N12', 'n', 'nar', 54.58, 57.4, 'Галина шукала цей зошит дванадцять років.', ''), ('N12b', 'n', 'nar', 57.76, 60.4, 'Думала — згорів разом зі старою кухнею.', ''), ('N13', 'n', 'nar', 60.9, 62.76, 'А Оля його вберегла.', ''), ('N13b', 'n', 'nar', 63.22, 66.0, 'І кожну сторінку підписала: «Мамине».', ''), ('G3', 'p', 'hal', 4.86, 6.9, 'Я ж навіть адреси не знаю...', 'q'), ('N15', 'n', 'nar', 66.94, 68.7, 'Оля закрила зошит.', ''), ('N15b', 'n', 'nar', 68.75, 70.86, 'На обкладинці — адреса.', ''), ('N15c', 'n', 'nar', 70.9, 73.72, "І дата. Субота. Дев'ята ранку.", ''), ('N16', 'n', 'nar', 74.6, 77.02, 'Галина глянула на календар у майстерні.', ''), ('N16b', 'n', 'nar', 77.48, 79.45, 'Була субота. Восьма сорок.', ''), ('N17', 'n', 'nar', 80.3, 83.72, 'А в склі, за Олиним вікном, стояла дівчинка.', ''), ('N17b', 'n', 'nar', 83.95, 85.2, 'У червоному пальті.', ''), ('N17c', 'n', 'nar', 85.6, 87.1, 'І махала комусь рукою.', '')]
bounds={}
for k in A:
    items=sorted([(a,b,i) for i,(id_,w,kk,a,b,_,_) in enumerate(L) if kk==k])
    for j,(a,b,i) in enumerate(items):
        lo=(items[j-1][1]+a)/2 if j>0 else 0.0
        hi=(b+items[j+1][0])/2 if j+1<len(items) else 999
        bounds[i]=(lo,hi)
GAP=0.12
EXTRA={'N1b':0.9,'N2b':0.4,'N2c':0.8,'N3b':0.5,'L1':0.6,'N5c':0.4,'G1':1.0,'N7':0.3,'N7b':0.7,'N8b':0.5,'N8c':0.6,'G2':0.5,'L2':0.8,'N11':0.4,'N11b':1.3,'N12b':0.7,'N13b':0.8,'G3':0.8,'N15c':0.8,'N16':0.4,'N16b':1.1,'N17b':0.5}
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
