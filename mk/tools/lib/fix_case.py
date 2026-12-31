# Для кліпів Flow з вузьким (боковим) кейсом: прибирає його й підставляє плаский кейс з m_count.
# python3 fix_case.py tada aha hswipe heart ba   (запускати ПІСЛЯ key.py)
import sys,os,numpy as np
from PIL import Image
A=os.environ.get('MK_ASSETS','/home/claude/mkwork/assets')
src=np.array(Image.open(f'{A}/fr/m_count/0010.png')).astype(np.float32)
case=np.zeros_like(src); case[660:,:172]=src[660:,:172]
for d in sys.argv[1:]:
    for f in sorted(os.listdir(f'{A}/fr/{d}')):
        im=np.array(Image.open(f'{A}/fr/{d}/{f}')).astype(np.float32)
        im[660:,:150,3]=0
        a=im[...,3:4]/255; ca=case[...,3:4]/255; oa=a+ca*(1-a)
        rgb=(im[...,:3]*a+case[...,:3]*ca*(1-a))/np.maximum(oa,1e-6)
        Image.fromarray(np.dstack([rgb,oa*255]).clip(0,255).astype(np.uint8),'RGBA').save(f'{A}/fr/{d}/{f}',compress_level=1)
    print('fixed',d)
