# Скільки разів кожен рух уже використано в роликах (для вибору найрідших)
import glob,re,collections,json,os
c=collections.Counter()
for f in glob.glob('/home/claude/v*/script.js'):
    m=re.search(r'const CS=\[(.*?)\];',open(f).read())
    if m:
        for x in re.findall(r"['\"]([a-z_0-9]+)['\"]",m.group(1)): c[x]+=1
fr=[d for d in os.listdir('/home/claude/clips/fr') if os.path.isdir('/home/claude/clips/fr/'+d)]
for d in sorted(fr,key=lambda d:c[d]): print(f'{c[d]:3d}  {d}')
