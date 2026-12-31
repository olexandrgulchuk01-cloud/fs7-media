# Перевіряє відрізки рухів (CS) ролика: діапазони з good.json і однаковий стан кейса.
import json,re,sys,os
A=os.environ.get('MK_ASSETS','/home/claude/mkwork/assets'); W=os.environ.get('MK_WORK','/home/claude/mkwork')
g=json.load(open(os.path.join(os.path.dirname(__file__),'good.json')))
HAND={'gest','talk1','talk2','thumbs','react','case','case2','holo','present','snap','walkA','walkB','walkin'}
bad=0
for v in sys.argv[1:]:
    d=v if os.path.isdir(v) else os.path.join(W,v)
    s=open(f'{d}/index.html').read();T=json.load(open(f'{d}/timing.json'));L=T['L'];END=T['END']
    segs=eval(re.search(r'const CS=(\[.*?\]);',s,re.S).group(1).replace('L[','L_[').replace('END','END_'),{'L_':L,'END_':END})
    states=set()
    for a,b,c,s0,*_ in segs:
        if c not in g: bad+=1; print(v,'UNKNOWN CLIP',c); continue
        if not os.path.isdir(f'{A}/fr/{c}'): bad+=1; print(v,'NO FRAMES',c)
        e=s0+(min(b,END)-a); ok=any(lo<=s0 and e<=hi+0.05 for lo,hi in g[c]); states.add('hand' if c in HAND else 'floor')
        if c.startswith('m_') and e>4.96: bad+=1; print(v,'m_ clip too long',c,round(e,2))
        if not ok: bad+=1; print(v,'BAD RANGE',c,s0,round(e,2))
    if len(states)>1: bad+=1; print(v,'MIXED case states',states)
    print(v,'ok' if not bad else 'issues')
sys.exit(1 if bad else 0)
