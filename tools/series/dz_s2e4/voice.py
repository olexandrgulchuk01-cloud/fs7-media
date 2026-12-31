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
A={k:load(R+f'/raw/{k}.mp3') for k in ['nar_a','luk_a','olya_a','iry_a','cho_a']}
pk=np.percentile(np.abs(A['nar_a']),99.9)
def lvl(x,g=0.92): return x/np.percentile(np.abs(x),99.9)*pk*g
def cut(k,a,b,g=1.0,sq=True):
    a=max(0,a-0.04); b=b+0.06
    x=A[k][int(a*SR):int(min(b,len(A[k])/SR)*SR)]
    if sq: x=squeeze(x)
    x=fd(x); return lvl(x,0.92*g) if k!='nar_a' else x
L=[('N1','n','nar_a',0.0,5.50,'Дванадцятирічна Оля прийшла по доказ: мачуха її ненавидить,',''),
   ('N2','n','nar_a',6.12,8.18,'і тато має це побачити.',''),
   ('N3','n','nar_a',9.64,10.76,'Скло потемніло.',''),
   ('N4','n','nar_a',11.28,13.80,'І з нього подивилася мачуха.',''),
   ('O1','o','olya_a',0.0,0.86,'Бачите?','q'),
   ('O2','o','olya_a',1.27,2.40,'Я ж казала!','q'),
   ('L1','l','luk_a',0.0,1.76,'Скло не бреше.','q'),
   ('L2','l','luk_a',2.22,3.78,'Але й не каже, за що.','q'),
   ('N5','n','nar_a',14.78,18.48,'Два роки Оля не торкнулася жодного її пирога.',''),
   ('N6','n','nar_a',18.96,20.70,'Не відповідала на «добраніч».',''),
   ('N7','n','nar_a',21.18,23.84,'Рвала листівки з підписом «Іра».',''),
   ('O3','o','olya_a',5.95,7.62,'Ти мені ніхто.','q'),
   ('O4','o','olya_a',8.10,8.86,'Чуєш?','q'),
   ('O5','o','olya_a',9.19,10.40,'Ніхто.','q'),
   ('N8','n','nar_a',24.70,29.86,'Тієї ночі Ірина довго сиділа на кухні над Олиним шкільним фото.',''),
   ('I1','i','iry_a',0.0,2.00,'Я не вмію її любити.','q'),
   ('I2','i','iry_a',3.85,5.45,'Вона мені не дає.','q'),
   ('L3','l','luk_a',4.98,8.04,'Найчастіше ненавидять не тих, кого не люблять.','q'),
   ('L4','l','luk_a',9.04,10.92,'А тих, кому не дали любити.','q'),
   ('N9','n','nar_a',30.10,32.42,'Оля бігла додому під дощем.',''),
   ('N10','n','nar_a',32.62,36.00,'На ґанку, з рушником, стояла Ірина.',''),
   ('N11','n','nar_a',36.68,40.46,'Оля зупинилася. І вперше не відвернулася.',''),
   ('I3','i','iry_a',9.80,10.75,'Замерзла?','q'),
   ('I4','i','iry_a',13.22,14.21,'Іди сюди.','q'),
   ('N12','n','nar_a',41.32,44.56,'У дзеркалі обличчя мачухи повільно розтануло.',''),
   ('N13','n','nar_a',45.40,49.50,'А на порозі вже стояв чоловік у дорогому пальті.',''),
   ('C1','c','cho_a',0.0,1.15,'Покажи мені всіх.','q'),
   ('C2','c','cho_a',2.47,4.40,'Мене ненавидить пів міста.','q'),
   ('N14','n','nar_a',50.76,56.16,'Іноді ненависть — це просто чужа втома від нашого «ні».',''),
   ('N15','n','nar_a',57.58,63.10,'Кого ти так довго відштовхуєш, що він уже майже перестав стукати?','')]
GAP={'default':0.30}
EXTRA={'N2':0.15,'N4':0.2,'O2':0.3,'L2':0.7,'N7':0.2,'O5':0.6,'I2':0.4,'L4':0.8,'N10':0.1,'N11':0.15,'I4':0.6,'N12':0.4,'N13':0.15,'C2':0.9,'N14':0.4}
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
