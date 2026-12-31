import json,subprocess
W=json.load(open('a16.wav.json'))['words']
K=0.42; MIN=0.25
DIP_NEXT={'Ярмарок','Ярморог','Тридцять','Ганна'}  # перевіряємо по контексту нижче
segs_rm=[]
for i in range(len(W)-1):
    pe=W[i][1]; ns=W[i+1][0]; g=ns-pe
    if g<=MIN: continue
    r=g-(MIN+(g-MIN)*K)
    nxt=W[i+1][2].strip(); prot=0.26
    # перед сценами з dip/dipin (N5 Ярмарок, N8 Тридцять років… тарілку, N10 Ганна притулила)
    if nxt.startswith('Ярмар') or (nxt=='Тридцять' and i>5) or (nxt=='Ганна' and W[i+2][2].strip().startswith('притул')): prot=0.75
    b=ns-prot; a=b-r
    if a<pe+0.08: a=pe+0.08
    if b-a<0.04: continue
    segs_rm.append((round(a,3),round(b,3),nxt))
tot=sum(b-a for a,b,_ in segs_rm)
print(len(segs_rm),'cuts, removed',round(tot,2),'s')
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','orig.mp4']))
keep=[];t=0
for a,b,_ in segs_rm: keep.append((t,a)); t=b
keep.append((t,dur))
json.dump({'rm':segs_rm,'keep':keep},open('cuts.json','w'),ensure_ascii=False)
F=[]
for j,(a,b) in enumerate(keep):
    F.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{j}]")
    fo=max(0,(b-a)-0.012)
    F.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={fo:.3f}:d=0.012[a{j}]")
F.append(''.join(f'[v{j}][a{j}]' for j in range(len(keep)))+f'concat=n={len(keep)}:v=1:a=1[vv][aa]')
F.append('[aa]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]')
open('fc.txt','w').write(';\n'.join(F))
print('new dur',round(dur-tot,2))
