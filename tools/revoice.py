# usage: revoice.py <old_script.py> <voice.mp3> <workdir> <outname>
import sys,os,re,json,subprocess,numpy as np
from scipy.io import wavfile
old_py,voice,wd,outname=sys.argv[1:5]; old_py=os.path.abspath(old_py); os.makedirs(wd,exist_ok=True)
sh=lambda *a: subprocess.run(list(a),check=True,capture_output=True)
sh('ffmpeg','-y','-i',voice,'-ar','48000','-ac','1',f'{wd}/raw.wav')
# compress silences > 0.55 s to 0.5 s
r=subprocess.run(['ffmpeg','-i',f'{wd}/raw.wav','-af','silencedetect=n=-38dB:d=0.75','-f','null','-'],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',r)]; se=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]
sr,x=wavfile.read(f'{wd}/raw.wav'); L=len(x)/sr
cuts=[]
for a,b in zip(ss,se):
    if a<0.05: cuts.append((0,max(0,b-0.05))); continue      # leading silence
    if b>=L-0.05: cuts.append((a+0.4,L)); continue            # trailing
    cuts.append((a+0.33,b-0.33))
keep=[];cur=0
for a,b in cuts:
    if b>a: keep.append((cur,a)); cur=b
keep.append((cur,L))
y=np.concatenate([x[int(a*sr):int(b*sr)] for a,b in keep if b>a])
wavfile.write(f'{wd}/v.wav',sr,y)
sh('ffmpeg','-y','-i',f'{wd}/v.wav','-c:a','libmp3lame','-q:a','2',f'{wd}/voice.mp3')
sh('ffmpeg','-y','-i',f'{wd}/v.wav','-ar','16000',f'{wd}/v16.wav')
from faster_whisper import WhisperModel
m=WhisperModel(os.environ.get('WHISPER','small'),compute_type='int8')
_,z=wavfile.read(f'{wd}/v16.wav'); z=(z/32768).astype(np.float32)
segs,_=m.transcribe(z,language='uk',word_timestamps=True,beam_size=5)
W=[(w.start,w.end,w.word.strip()) for s in segs for w in s.words if re.search(r'\w',w.word)]
_M=[]
for w in W:
    if _M and _M[-1][2].lower().strip('.,')=='не' and w[2].lower().startswith('має'): _M[-1]=(_M[-1][0],w[1],'немає'); continue
    _M.append(w)
W=_M
text=' '.join(w[2] for w in W); open(f'{wd}/whisper.txt','w').write(text)
# silences in new voice to snap word starts
r=subprocess.run(['ffmpeg','-i',f'{wd}/v.wav','-af','silencedetect=n=-38dB:d=0.2','-f','null','-'],capture_output=True,text=True).stderr
sil=list(zip([float(v) for v in re.findall(r'silence_start: ([\d.]+)',r)],[float(v) for v in re.findall(r'silence_end: ([\d.]+)',r)]))
def snap(t):
    for a,b in sil:
        if a-0.15<=t<=b+0.15: return b
    return t
src=open(old_py).read()
m_=re.search(r"SUBS\[:\] = (\[.*?\])\n",src,re.S); old=eval(m_.group(1))
cnt=lambda t: len(re.findall(r"[\w'’]+",t))
assert sum(cnt(o[0]) for o in old)==len(W), (sum(cnt(o[0]) for o in old),len(W),text)
i=0;new=[]
for t,a,b in old:
    n=cnt(t); ws=W[i:i+n]; i+=n
    st=0.0 if not new else snap(ws[0][0])
    new.append((t,round(st,2),round(ws[-1][1],2)))
DUR=round(len(y)/sr+0.3,2)
S=[(t,a,(new[k+1][1] if k+1<len(new) else round(DUR-0.3,2))) for k,(t,a,b) in enumerate(new)]
oldDUR=float(re.search(r"DUR = ([\d.]+)",src).group(1))
olds=[o[1] for o in old]+[oldDUR]; news=[n[1] for n in new]+[DUR]
hdr=f"\nimport numpy as _np\n_OLD={olds}\n_NEW={news}\ndef M(t): return float(_np.interp(t,_OLD,_NEW))\n"
src=src.replace(f"DUR = {m_ and re.search(r'DUR = ([\d.]+)',src).group(1)}", hdr+f"DUR = {DUR}",1)
src=src.replace(m_.group(0),"SUBS[:] = "+repr(S)+"\n")
src=re.sub(r"\nXF = ", "\nSC = [(s[0], M(s[1]), M(s[2])) + tuple(s[3:]) for s in SC]\nXF = ",src,count=1)
src=re.sub(r"question\(im, t, ([\d.]+),", r"question(im, t, M(\1),",src)
src=src.replace("def add(sig, at, g):\n    i = int(at * SR)","def add(sig, at, g):\n    at = M(at); i = int(at * SR)")
src=re.sub(r"mus \*= np\.interp\(T, \[0, ([\d., ]+), DUR\]", lambda mm: "mus *= np.interp(T, [0, "+", ".join(f"M({v.strip()})" for v in mm.group(1).split(','))+", DUR]",src)
src=re.sub(r"enc\('s\d+'", f"enc('{outname}'",src)
open(f'{os.path.dirname(old_py)}/{outname}.py','w').write(src)
print('DUR',oldDUR,'->',DUR); print(text)
for o,n in zip(old,S): print(f"{o[1]:6.2f} -> {n[1]:6.2f}  {o[0]}")
