# usage: stretch.py in.wav out.wav add  — додає `add` с тиші в паузи між фразами (>0.33 с) за Whisper
import sys,re,json,numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel
import librosa
i,o,add=sys.argv[1],sys.argv[2],float(sys.argv[3])
sr,x=wavfile.read(i)
y16=librosa.resample(x.astype(np.float32)/32768,orig_sr=sr,target_sr=16000)
m=WhisperModel('small',compute_type='int8')
segs,_=m.transcribe(y16,language='uk',word_timestamps=True,beam_size=5)
W=[(w.start,w.end,w.word.strip()) for s in segs for w in s.words if re.search(r'\w',w.word)]
out=[];cur=0
for k in range(len(W)-1):
    g=W[k+1][0]-W[k][1]
    if g>0.33:
        mid=int(((W[k][1]+W[k+1][0])/2)*sr); out.append(x[cur:mid]); out.append(np.zeros(int(add*sr),x.dtype)); cur=mid
out.append(x[cur:]); y=np.concatenate(out); wavfile.write(o,sr,y); print(o,round(len(y)/sr,2))
