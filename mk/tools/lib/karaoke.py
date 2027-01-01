# karaoke.py vNN [rep.json] — субтитри-караоке з voice.stt.json: групи по 1–3 слова, ключове слово в <b>.
# rep.json (необов'язково): {"replace": {"клод":"Claude",...}, "key": ["PDF","токенів",...], "fix": {"5.3":"текст", "6.58": null}}
import json,re,sys,os
d=os.path.join(os.environ.get('MK_WORK','/home/claude/mkwork'),sys.argv[1])
cfg=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {}
REP={'клода':'Claude','Клода':'Claude','клод':'Claude','Клод':'Claude','клоду':'Claude','Клоду':'Claude','-код':'Code','ПДФ':'PDF','пдф':'PDF','гітхабі':'GitHub','гідхабі':'GitHub'}
REP.update(cfg.get('replace',{}))
KEY=set(cfg.get('key',[]))
stt=json.load(open(os.path.join(d,'voice.stt.json')))
W=[(w['w'],w['s']) for s in stt for w in s['words']]
out=[];g=[];t0=None
def flush():
    global g,t0
    if g: out.append([round(t0,2),' '.join(g)]); g=[];t0=None
for raw,s in W:
    core=re.sub(r'[.,!?«»]','',raw)
    w=REP.get(core,core)
    if not w: continue
    hl=bool(re.search(r'\d',w)) or w in KEY or w.lower() in {k.lower() for k in KEY}
    if t0 is None: t0=s
    g.append(f'<b>{w}</b>' if hl else w)
    if len(g)>=3 or re.search(r'[.,!?]$',raw): flush()
flush()
for k,v in cfg.get('fix',{}).items():
    for o in out:
        if abs(o[0]-float(k))<.01: o[1]=v
out=[o for o in out if o[1]]
p=os.path.join(d,'cap.js'); old=open(p).read() if os.path.exists(p) else ''
cs=old[old.index(';const CS='):] if ';const CS=' in old else ';const CS=[];\n'
open(p,'w').write('const CAP='+json.dumps(out,ensure_ascii=False)+cs)
print(len(out),'груп субтитрів')
