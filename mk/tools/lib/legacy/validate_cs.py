import json,re,sys
g=json.load(open('/home/claude/clips/good.json'))
HAND={'gest','talk1','talk2','thumbs','react','case','case2','holo','present','snap','walkA','walkB','walkin'}
bad=0
for v in sys.argv[1:]:
    s=open(f'/home/claude/{v}/index.html').read();T=json.load(open(f'/home/claude/{v}/timing.json'));L=T['L'];END=T['END']
    segs=eval(re.search(r'const CS=(\[.*?\]);\n',s,re.S).group(1).replace('L[','L_[').replace('END','END_'),{'L_':L,'END_':END})
    states=set()
    for a,b,c,s0,*_ in segs:
        e=s0+(min(b,END)-a); ok=any(lo<=s0 and e<=hi+0.05 for lo,hi in g[c]); states.add('hand' if c in HAND else 'floor')
        if not ok: bad+=1; print(v,'BAD RANGE',c,s0,round(e,2))
    if len(states)>1: bad+=1; print(v,'MIXED case states',states)
    print(v,'ok' if not bad else 'issues')
