import subprocess, numpy as np, sys, os
A=os.environ.get('MK_ASSETS','/home/claude/mkwork/assets')
from PIL import Image
W,H=720,1280; S=0.7; OW,OH=round(W*S),round(H*S)
def run(name):
    out=f'{A}/fr/{name}'; os.makedirs(out,exist_ok=True)
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f'{A}/clips_src/{name}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    i=0; stats=[]
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        f=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
        r,g,bb=f[...,0],f[...,1],f[...,2]
        d=g-np.maximum(r,bb)
        a=1-np.clip((d-40)/(110-40),0,1)          # green dominance -> transparent
        mx=np.maximum(r,bb)
        g2=np.where(d>0,np.minimum(g,mx+ (g-mx)*0.15),g)   # despill
        rgb=np.stack([r,g2,bb],-1)
        a[:, :6]=0; a[:, -6:]=0; a[:4,:]=0; a[-4:,:]=0
        rgba=np.dstack([rgb,a*255]).clip(0,255).astype(np.uint8)
        im=Image.fromarray(rgba,'RGBA').resize((OW,OH),Image.LANCZOS)
        im.save(f'{out}/{i:04d}.png',compress_level=1)
        if i==0:
            al=np.array(im)[...,3]; ys,xs=np.where(al>128); stats=(xs.min(),xs.max(),ys.min(),ys.max())
        i+=1
    p.wait(); print(name,i,'frames',stats)
for n in sys.argv[1:]: run(n)
