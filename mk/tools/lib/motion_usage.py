# Скільки разів кожен рух уже використано в роликах (брати найрідші, що підходять за змістом).
import glob,re,collections,os
A=os.environ.get('MK_ASSETS','/home/claude/mkwork/assets'); W=os.environ.get('MK_WORK','/home/claude/mkwork')
c=collections.Counter()
for f in glob.glob(f'{W}/v*/script.js')+glob.glob(f'{W}/v*/cap.js'):
    if f.endswith('script.js') and os.path.exists(f[:-9]+'cap.js'): continue
    m=re.search(r'const CS=\[(.*?)\];',open(f).read())
    if m:
        for x in re.findall(r"['\"]([a-z_0-9]+)['\"]",m.group(1)): c[x]+=1
fr=[d for d in os.listdir(f'{A}/fr') if os.path.isdir(f'{A}/fr/'+d)]
for d in sorted(fr,key=lambda d:c[d]): print(f'{c[d]:3d}  {d}')
