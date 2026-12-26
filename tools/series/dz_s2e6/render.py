import os, sys, json, re, subprocess
sys.path.insert(0,'/home/claude/fs7-media/tools/series')
import numpy as np
from PIL import Image, ImageDraw
from common import *
R='/home/claude/work'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']
def st(i,lead=0.12): return max(0.0,S[i]['t0']-lead)
# (start, frame, z0, z1, c0, c1, trans, opts)
SH=[(0.0,'f02_показуй',1.10,1.22,(0.5,0.36),(0.5,0.33),'cut',{}),
    (st('N1b'),'f01_обличчя_в_склі',1.04,1.16,(0.55,0.45),(0.58,0.40),'flash',{}),
    (st('T1'),'f02_показуй',1.7,1.8,(0.5,0.25),(0.5,0.24),'cut',{'shake':(0.0,0.25)}),
    (st('N2'),'f01_обличчя_в_склі',1.6,1.8,(0.62,0.33),(0.62,0.31),'flash',{}),
    (st('N2b'),'f01_обличчя_в_склі',2.3,2.5,(0.63,0.30),(0.63,0.29),'cut',{}),
    (st('N3'),'f03_хлопчик_у_склі',1.02,1.12,(0.5,0.45),(0.5,0.43),'cut',{}),
    (st('N4'),'f03_хлопчик_у_склі',1.7,1.95,(0.58,0.40),(0.58,0.37),'flash',{'shake':(0.0,0.35)}),
    (st('T2'),'f04_впізнала',1.04,1.16,(0.5,0.40),(0.5,0.37),'cut',{'shake':(0.0,0.3)}),
    (st('L1'),'L1_лукаш',1.04,1.14,(0.6,0.42),(0.6,0.40),'dip',{}),
    (st('N5',0.4),'f05_клас_1986',1.04,1.16,(0.45,0.5),(0.45,0.46),'dipin',{'mem':1}),
    (st('N6'),'f05_клас_1986',1.6,1.72,(0.42,0.68),(0.42,0.66),'cut',{'mem':1}),
    (st('N6b'),'f06_зошит',1.04,1.18,(0.55,0.5),(0.5,0.48),'cut',{'mem':1}),
    (st('N7'),'f07_рве_аркуші',1.04,1.14,(0.5,0.5),(0.5,0.47),'flash',{'mem':1}),
    (st('T3'),'f07_рве_аркуші',1.9,2.0,(0.38,0.30),(0.38,0.29),'cut',{'mem':1,'shake':(0.0,0.3)}),
    (st('N8'),'f08_клас_сміється',1.04,1.16,(0.55,0.4),(0.55,0.36),'cut',{'mem':1}),
    (st('N8b'),'f08_клас_сміється',1.6,1.7,(0.62,0.72),(0.62,0.70),'cut',{'mem':1,'dk':1}),
    (st('L2',0.3),'L2_лукаш_горно',1.04,1.14,(0.5,0.42),(0.5,0.40),'dip',{}),
    (st('N9',0.4),'f09_автобус',1.04,1.16,(0.5,0.5),(0.5,0.46),'dipin',{}),
    (st('N10'),'f10_хата',1.0,1.12,(0.5,0.55),(0.5,0.45),'cut',{}),
    (st('N10b'),'f10_хата',2.2,2.4,(0.57,0.38),(0.57,0.38),'cut',{}),
    (st('N11'),'f11_ганок',1.04,1.16,(0.5,0.5),(0.45,0.45),'cut',{}),
    (st('S1'),'f12_тарас',1.04,1.14,(0.5,0.40),(0.5,0.37),'cut',{}),
    (st('N12',0.3),'f13_скринька',1.04,1.14,(0.5,0.5),(0.48,0.55),'dip',{}),
    (st('N12b'),'f13_скринька',1.6,1.7,(0.48,0.56),(0.48,0.55),'cut',{}),
    (st('N13'),'f14_портрет',1.04,1.16,(0.5,0.45),(0.48,0.40),'cut',{}),
    (st('N13b'),'f15_вчителька_сльози',1.04,1.14,(0.5,0.40),(0.5,0.37),'cut',{}),
    (st('N14',0.4),'f16_лукаш_бачить_себе',1.0,1.12,(0.5,0.5),(0.5,0.47),'flash',{}),
    (st('N14b'),'f16_лукаш_бачить_себе',1.6,1.9,(0.38,0.40),(0.38,0.36),'cut',{'shake':(0.0,0.35)}),
    (st('N15',0.6),'f15_вчителька_сльози',1.6,1.72,(0.48,0.33),(0.48,0.31),'dipin',{}),
    (st('N16',0.4),'x_s1e1_23',1.0,1.12,(0.5,0.5),(0.5,0.47),'dip',{}),
]
HL={w:AMBER for w in ['двійки','пробачив','показуй','обличчями','облич','гаснути','хлопчик','тарас','тарас...','мельник','пам\'ятає','малював','вирвала','аркуші','крила','хліб','два','засміявся','малюнках','сорок','склеєні','кожен','портрет','себе','ожило','слово','звучить','чекав']}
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
    t1=spaced('ДЗЕРКАЛО ПРАВДИ',font(F_UI_SEMI,40),WHITE+(255,),9); t2=spaced('СЕЗОН 2 · СЕРІЯ 6',font(F_UI_SEMI,28),AMBER+(255,),6)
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
