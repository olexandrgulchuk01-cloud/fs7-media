import sys,json
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[2] if len(sys.argv)>2 else 'small',device='cpu',compute_type='int8')
import wave,numpy as np
w=wave.open(sys.argv[1]);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
segs,_=m.transcribe(a,language='uk',word_timestamps=True,vad_filter=False,beam_size=5)
W=[];T=[]
for s in segs:
    T.append(s.text)
    for w in s.words: W.append((round(w.start,3),round(w.end,3),w.word))
json.dump({'words':W,'text':' '.join(T)},open(sys.argv[1]+'.json','w'),ensure_ascii=False)
g=[W[i+1][0]-W[i][1] for i in range(len(W)-1)]
p=[x for x in g if x>0.25]
import statistics as st
print('words',len(W),'pauses>0.25',len(p),'mean',round(st.mean(p),3),'median',round(st.median(p),3))
print(' '.join(T))
