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
A={k:load(R+f'/raw/{k}.mp3') for k in ['nar_a','luk_a','pet_a','vdo_a','div_b']}
pk=np.percentile(np.abs(A['nar_a']),99.9)
def lvl(x,g=0.92): return x/np.percentile(np.abs(x),99.9)*pk*g
def cut(k,a,b,g=1.0,sq=True):
    x=A[k][int(a*SR):int(min(b,len(A[k])/SR)*SR)]
    if sq: x=squeeze(x)
    x=fd(x); return lvl(x,0.92*g) if k!='nar_a' else x
# (id, who, src, a, b, text, style)
L=[('N1','n','nar_a',0.0,3.80,'Петро прийшов спитати про сусіда, якого вчора поховали.',''),
   ('N2','n','nar_a',5.15,7.42,'Але скло показує тільки живих.',''),
   ('P1','p','pet_a',0.0,0.70,'Я?..','q'),
   ('P2','p','pet_a',2.75,4.15,'Це ж я.','q'),
   ('L1','l','luk_a',0.0,2.42,'Він тебе не ненавидів.','q'),
   ('L2','l','luk_a',3.62,5.05,'Ненавидиш себе ти.','q'),
   ('N3','n','nar_a',9.58,14.27,'Тридцять років тому Петро вночі пересунув паркан на півметра в Василів город.',''),
   ('N4','n','nar_a',15.32,17.10,'Василь побачив це вранці.',''),
   ('N5','n','nar_a',17.88,19.27,'І не сказав ні слова.',''),
   ('N6','n','nar_a',20.39,22.44,'Тільки перестав вітатися.',''),
   ('P3','p','pet_a',6.17,10.55,'Я все чекав, що він прийде сваритися.','q'),
   ('P4','p','pet_a',12.19,14.37,'А він мовчав.','q'),
   ('L3','l','luk_a',9.07,10.50,'Його вже не спитаєш.','q'),
   ('L4','l','luk_a',12.46,14.12,'Але паркан ще стоїть.','q'),
   ('N7','n','nar_a',23.73,28.96,'Тієї ж ночі Петро викопав стовпи і переніс паркан назад, на стару межу.',''),
   ('N8','n','nar_a',30.38,34.03,"На світанку на подвір'я вийшла Василева вдова з ліхтарем.",''),
   ('V1','v','vdo_a',0.0,3.22,'Він казав, що ви колись самі його повернете.','q'),
   ('V2','v','vdo_a',5.36,6.61,'Чекав до останнього.','q'),
   ('N9','n','nar_a',35.16,37.75,'А тріщина на дзеркалі подовшала.',''),
   ('N10','n','nar_a',38.81,41.76,'На порозі вже стояла дівчинка в мокрій куртці.',''),
   ('G1','g','div_b',0.0,2.48,'Мачуха мене ненавидить.','q'),
   ('G2','g','div_b',3.62,5.57,'Покажіть це татові.','q'),
   ('N11','n','nar_a',43.28,46.11,'Найважче пробачити не ворога.',''),
   ('N12','n','nar_a',47.32,50.23,'А себе, коли вже нема в кого просити.',''),
   ('N13','n','nar_a',51.52,57.47,'Кому ти досі не сказав «вибач», бо чекаєш, що він прийде першим?','')]
GAP={'default':0.30}
EXTRA={'N2':0.15,'L2':0.7,'N6':0.25,'P4':0.3,'L4':0.8,'N7':0.2,'V2':0.6,'N9':0.15,'G2':0.9,'N12':0.35}
t=0.25; pieces=[]; sent=[]
for i,(id_,who,k,a,b,txt,st) in enumerate(L):
    seg=cut(k,a,b, g=(0.95 if who=='g' else 1.0), sq=(who!='n' or id_=='N11'))
    pieces.append((seg,t)); sent.append(dict(id=id_,who=who,text=txt,style=st,t0=round(t,3),t1=round(t+len(seg)/SR,3)))
    t+=len(seg)/SR+GAP['default']+EXTRA.get(id_,0)
DUR=t+3.0
N=int(DUR*SR); out=np.zeros(N)
for seg,at in pieces: i=int(at*SR); out[i:i+len(seg)]+=seg[:N-i]
np.save(R+'/dialog.npy',out)
json.dump({'sent':sent,'dur':round(DUR,2)},open(R+'/sent.json','w'),ensure_ascii=False,indent=0)
for s in sent: print(s['id'],s['t0'],s['t1'],s['text'])
print('DUR',DUR)
