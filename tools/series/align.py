import subprocess,re,numpy as np
S="""Чоловіки рідко кажуть «я тебе люблю».|Вони кажуть це інакше.|І ми роками цього не чуємо.|Майстерня Яреми.|Сьома вечора.|Дзвіночок над дверима.|Заходить хлопець.|Марко.|Куртка нарозхрист.|Кладе на стіл годинник.|Старий, на потертому шкіряному ремінці.|Скло тріснуте навскіс.|Ярема не бере грошей.|Він бере історії.|Батько носив його тридцять років.|Знімав тільки в душі.|Шість років тому вони посварилися.|Через інститут, який Марко кинув.|Батько сказав.|Марко сказав щось гірше.|Батько схопив його за руку.|Годинник ударився об одвірок.|Скло тріснуло.|Відтоді вони не говорили.|Шість років.|Минулого тижня мама передала годинник у пакеті.|Без записки.|Тільки сказала.|Ярема відкриває задню кришку.|На сталі — подряпини.|Нерівні цифри, ніби різали кінчиком ножа.|Дата.|Марко мовчить.|Це його день народження.|Ярема каже лише одне.|Марко дістає телефон.|Контакт «Тато».|Заблокований.|Палець зависає над екраном.|Увечері Ярема записує історію в старий зошит.|І тут дзвонить телефон.|Стаціонарний.|Яким ніхто не користувався років десять.|Ярема знімає трубку.|Тиша.|І хтось дихає.""".split('|')
o=subprocess.run(['ffmpeg','-i','narrator.mp3','-af','silencedetect=n=-35dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
gaps=list(zip(st,en))[:-1] if en[-1]>86.9 else list(zip(st,en))
END=st[-1] if en[-1]>86.9 else 87.17
w=np.array([len(re.sub(r'[^\w]','',s))+4 for s in S],float)
G=len(gaps); K=len(S)-1
rate=(END-0.05)/w.sum()
INF=1e9
# dp[k][g]: best cost placing k-th boundary at gap g
cost=np.full((K,G),INF); bk=np.zeros((K,G),int)
for g in range(G):
    d=gaps[g][0]-0.0; cost[0,g]=(d-w[0]*rate)**2/(w[0]*rate) - 3*(gaps[g][1]-gaps[g][0])
for k in range(1,K):
    for g in range(k,G):
        best=INF
        for h in range(k-1,g):
            d=gaps[g][0]-gaps[h][1]; e=w[k]*rate
            c=cost[k-1,h]+(d-e)**2/e - 3*(gaps[g][1]-gaps[g][0])
            if c<best: best=c; bk[k,g]=h
        cost[k,g]=best
# last segment
best=INF
for g in range(G):
    d=END-gaps[g][1]; e=w[-1]*rate; c=cost[K-1,g]+(d-e)**2/e
    if c<best: best=c; gl=g
idx=[gl]
for k in range(K-1,0,-1): idx.append(bk[k,idx[-1]])
idx=idx[::-1]
t0=0.0; out=[]
for k,s in enumerate(S):
    if k<K: t1=gaps[idx[k]][0]; out.append((s,round(t0,2),round(t1,2))); t0=gaps[idx[k]][1]
    else: out.append((s,round(t0,2),round(END,2)))
for x in out: print(x)
import json; json.dump(out,open('nsent.json','w'),ensure_ascii=False)
