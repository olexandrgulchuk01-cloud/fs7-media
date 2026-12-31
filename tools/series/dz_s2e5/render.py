import os, sys, json, re, subprocess
sys.path.insert(0,'/home/claude/fs7-media/tools/series')
import numpy as np
from PIL import Image, ImageDraw
from common import *
R='/home/claude/work'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']
def st(i,lead=0.12): return max(0.0,S[i]['t0']-lead)
# (start, frame, z0, z1, c0, c1, trans, opts)
SH=[(0.0,'f01_обличчя_в_склі',1.08,1.20,(0.45,0.42),(0.45,0.40),'cut',{}),
    (st('N2'),'f01_обличчя_в_склі',1.6,1.75,(0.40,0.34),(0.40,0.32),'flash',{}),
    (st('N2b'),'f02_захар',1.04,1.14,(0.5,0.40),(0.5,0.38),'cut',{}),
    (st('N3'),'f03_віра_в_склі',1.15,1.30,(0.45,0.40),(0.45,0.36),'flash',{'shake':(0.0,0.4)}),
    (st('N3b'),'f03_віра_в_склі',1.75,1.9,(0.42,0.28),(0.42,0.27),'cut',{}),
    (st('Z1'),'f02_захар',1.5,1.6,(0.52,0.28),(0.52,0.27),'cut',{'shake':(0.0,0.3)}),
    (st('Z1b'),'f02_захар',1.06,1.14,(0.5,0.42),(0.5,0.40),'cut',{}),
    (st('L1'),'L1_лукаш',1.04,1.14,(0.6,0.42),(0.6,0.40),'dip',{}),
    (st('L1b'),'L1_лукаш',1.8,1.9,(0.72,0.24),(0.72,0.23),'cut',{}),
    (st('N4',0.4),'f05_крамниця',1.04,1.18,(0.6,0.5),(0.65,0.45),'dipin',{'mem':1}),
    (st('N5'),'f06_будова',1.04,1.16,(0.45,0.5),(0.42,0.47),'cut',{'mem':1,'dk':1}),
    (st('N5b'),'f06_будова',1.7,1.8,(0.75,0.33),(0.75,0.32),'cut',{'mem':1,'dk':1}),
    (st('Z2'),'f07_кухня',1.04,1.14,(0.6,0.42),(0.62,0.40),'flash',{'mem':1}),
    (st('Z2b'),'f07_кухня',1.8,1.9,(0.30,0.33),(0.30,0.32),'cut',{'mem':1}),
    (st('N6',0.4),'f08_ранок',1.04,1.14,(0.6,0.5),(0.6,0.47),'dipin',{'dk':1}),
    (st('N6b'),'f08_ранок',1.9,2.0,(0.66,0.42),(0.66,0.41),'cut',{'dk':1}),
    (st('N7'),'f09_букет',1.04,1.16,(0.5,0.5),(0.5,0.45),'cut',{}),
    (st('N7b'),'f09_букет',1.5,1.6,(0.55,0.42),(0.55,0.40),'cut',{}),
    (st('L2',0.3),'L2_лукаш_горно',1.04,1.14,(0.5,0.42),(0.5,0.40),'dip',{}),
    (st('N8',0.4),'f10_пішки',1.0,1.18,(0.5,0.5),(0.5,0.45),'dipin',{}),
    (st('N9'),'f11_вікно',1.04,1.14,(0.55,0.5),(0.55,0.46),'cut',{}),
    (st('N10'),'f12_ключі_на_стіл',1.04,1.14,(0.5,0.55),(0.5,0.6),'cut',{}),
    (st('Z3'),'f12_ключі_на_стіл',1.7,1.8,(0.80,0.30),(0.80,0.29),'cut',{}),
    (st('V1'),'f13_віра_обличчя',1.04,1.14,(0.5,0.45),(0.5,0.43),'cut',{}),
    (st('V1b'),'f13_віра_обличчя',1.6,1.7,(0.5,0.36),(0.5,0.35),'cut',{'shake':(0.0,0.25)}),
    (st('N11',0.3),'f14_ключі',1.0,1.15,(0.45,0.6),(0.45,0.62),'dip',{}),
    (st('N12',0.4),'f03_віра_в_склі',1.0,1.35,(0.45,0.45),(0.43,0.33),'flash',{}),
    (st('N13',0.2),'f16_вчителька_поріг',1.0,1.3,(0.5,0.5),(0.45,0.42),'dip',{}),
    (st('T1'),'f17_вчителька',1.04,1.12,(0.5,0.42),(0.5,0.40),'cut',{}),
    (st('T2'),'f17_вчителька',1.5,1.6,(0.48,0.34),(0.48,0.33),'cut',{}),
    (st('N14',0.6),'f11_вікно',1.5,1.62,(0.55,0.42),(0.55,0.40),'dipin',{}),
    (st('N15',0.4),'x_s1e1_23',1.0,1.12,(0.5,0.5),(0.5,0.47),'dip',{}),
]
HL={w:AMBER for w in ['ворогів','обличчями','гаснути','віра','віра?..','ненавидить','заздрить','квіточки','бізнес','квіти','чужої','крамниці','сперечається','пішки','ключі','назад','мене...','захаре','зникло','вчителька','двійки','пробачив','вибрати','вирішуєш','добра','поруч']}
GLUE={'і','й','а','в','у','на','о','з','до','не','ні','що','про','як','бо','ще','це','ж','ти','він','його','мене','її','вже','уже','кого','кому','тих,','нашого','від','над','мені'}
f_sub=font(F_SUB,80); f_q=font(F_LORA_I,80,'SemiBold')
def chunks_of(text):
    w=text.split(); out=[];cur=[]
    for k,x in enumerate(w):
        cur.append(x); nxt=w[k+1] if k+1<len(w) else None
        bare=re.sub(r"[^\w']",'',x).lower()
        if nxt is None: out.append(cur);cur=[]
        elif (len(cur)>=3 or len(' '.join(cur))>=16 or x[-1] in '.,:?!»') and bare not in GLUE: out.append(cur);cur=[]
    return out
SUBS=[]
for s in J['sent']:
    chs=chunks_of(s['text']); wts=[len(' '.join(c))+3 for c in chs]; t=s['t0']; d=s['t1']-s['t0']
    for c,wg in zip(chs,wts):
        dd=d*wg/sum(wts)
        cols=[HL.get(re.sub(r"[^\w']",'',x).lower(),(255,238,214) if s['style'] else WHITE) for x in c]
        SUBS.append([t-0.05,t+dd,text_sprite(c,f_q if s['style'] else f_sub,cols,max_w=900)]); t+=dd
for k in range(len(SUBS)):
    nx=SUBS[k+1][0] if k+1<len(SUBS) else 999; SUBS[k][1]=min(SUBS[k][1]+0.3,nx)
def spaced(text,fnt,color,sp=8):
    w=sum(fnt.getlength(ch) for ch in text)+sp*(len(text)-1); a,d=fnt.getmetrics()
    im=Image.new('RGBA',(int(w)+40,a+d+40),(0,0,0,0)); dr=ImageDraw.Draw(im); x=20
    for ch in text: dr.text((x,20),ch,font=fnt,fill=color); x+=fnt.getlength(ch)+sp
    return im
def plate():
    t1=spaced('ДЗЕРКАЛО ПРАВДИ',font(F_UI_SEMI,40),WHITE+(255,),9); t2=spaced('СЕЗОН 2 · СЕРІЯ 5',font(F_UI_SEMI,28),AMBER+(255,),6)
    w=max(t1.width,t2.width)+60; h=t1.height+t2.height+20
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),18,fill=(12,12,14,150))
    im.alpha_composite(t1,((w-t1.width)//2,8)); im.alpha_composite(t2,((w-t2.width)//2,t1.height-6)); return im
PLATE=plate()
SRC={}
def src(k):
    if k not in SRC: SRC[k]=prep_source(R+f'/frames/{k}.jpg',scale=1.0)
    return SRC[k]
def shot_at(t):
    k=0
    for i,s in enumerate(SH):
        if s[0]<=t: k=i
    return k
def lerp(a,b,x): return a+(b-a)*x
def frame(t,i):
    k=shot_at(t); s0,fk,z0,z1,c0,c1,tr,op=SH[k]; s1=SH[k+1][0] if k+1<len(SH) else DUR
    x=(t-s0)/max(s1-s0,1e-3); xe=ease_io(x)*0.35+x*0.65
    z=lerp(z0,z1,xe); cx=lerp(c0[0],c1[0],xe); cy=lerp(c0[1],c1[1],xe); jit=(0,0)
    if 'shake' in op and op['shake'][0]<=t-s0<op['shake'][1]:
        a=10*(1-(t-s0-op['shake'][0])/(op['shake'][1]-op['shake'][0])); jit=(a*np.sin(t*140),a*np.cos(t*170))
    arr=np.asarray(kb_frame(src(fk),z,cx,cy,jit)).astype(np.float32)
    if op.get('mem'):
        l=arr.mean(2,keepdims=True); arr=l+(arr-l)*0.45; arr=arr*np.array([1.04,0.98,0.88])*0.92+14
    if op.get('dk'):
        yy=np.arange(arr.shape[0])[:,None,None]; band=np.exp(-((yy-1270)/230.0)**2); arr=arr*(1-0.62*band)
    ts=t-s0
    if tr=='flash' and ts<0.35: arr=arr+(255-arr)*max(0,1-ts/0.35)**2*0.85
    if tr=='dip' and ts<0.3: arr*=0.25+0.75*ease(ts/0.3)
    if tr=='dipin' and ts<0.6: arr*=ease(ts/0.6)
    # dip-out before next dip/dipin
    if k+1<len(SH) and SH[k+1][6] in ('dip','dipin'):
        tl=s1-t; dd=0.25 if SH[k+1][6]=='dip' else 0.4
        if tl<dd: arr*=0.25+0.75*ease(tl/dd) if SH[k+1][6]=='dip' else ease(tl/dd)
    if t>DUR-3.2: arr*=ease((DUR-0.4-t)/2.8)
    arr=finish(np.clip(arr,0,255).astype(np.uint8),i)
    fr=Image.fromarray(arr).convert('RGBA')
    if 0.3<t<4.0:
        a=min(ease((t-0.3)/0.5),ease((4.0-t)/0.5)); paste_center(fr,PLATE,W/2,250,alpha=a)
    for t0,t1,spr in SUBS:
        if t0<=t<t1:
            p=(t-t0)/0.12; paste_center(fr,spr,W/2,1270,alpha=ease_out(p),scale=0.94+0.06*ease_out(p))
    return fr.convert('RGB')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='stills':
        for t in [float(x) for x in sys.argv[2:]]:
            frame(t,0).resize((540,960)).save(R+f'/still_{t:.1f}.jpg')
        sys.exit()
    a,b=float(sys.argv[1]),float(sys.argv[2]); out=sys.argv[3]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    n0=int(round(a*FPS)); n1=int(round(b*FPS))
    for i in range(n0,n1): p.stdin.write(frame(i/FPS,i).tobytes())
    p.stdin.close(); p.wait()
