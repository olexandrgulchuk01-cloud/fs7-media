import os, sys, json, re, subprocess
sys.path.insert(0,'/home/claude/fs7-media/tools/series')
import numpy as np
from PIL import Image, ImageDraw
from common import *
R='/home/claude/work'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']
def st(i,lead=0.12): return max(0.0,S[i]['t0']-lead)
# (start, frame, z0, z1, c0, c1, trans, opts)
SH=[(0.0,'f01_lysty_selu',1.06,1.18,(0.45,0.5),(0.42,0.46),'cut',{}),
    (st('N1b'),'f02_porozhnia_skrynka',1.04,1.18,(0.5,0.45),(0.55,0.42),'cut',{}),
    (st('N2'),'f03_lyst_skliaru',1.04,1.16,(0.5,0.5),(0.58,0.45),'flash',{}),
    (st('L1'),'f04_lukash_na_stil',1.04,1.16,(0.45,0.45),(0.42,0.42),'cut',{}),
    (st('N3'),'f05_dyvylasia',1.04,1.16,(0.5,0.5),(0.55,0.45),'cut',{}),
    (st('N3b'),'f06_kukhnia_u_skli',1.04,1.14,(0.5,0.5),(0.6,0.45),'cut',{}),
    (st('N3b')+1.9,'f06_kukhnia_u_skli',1.9,2.15,(0.585,0.43),(0.585,0.41),'cut',{}),
    (st('V1'),'f07_marichko',1.04,1.16,(0.5,0.4),(0.5,0.37),'cut',{'shake':(0.0,0.25)}),
    (st('N4',0.4),'f08_pishla',1.04,1.16,(0.5,0.5),(0.5,0.45),'dipin',{'mem':1}),
    (st('V2'),'f09_ne_vertaisia',1.04,1.16,(0.5,0.4),(0.5,0.36),'flash',{'mem':1,'shake':(0.0,0.35)}),
    (st('N5',0.4),'f10_poshta',1.04,1.16,(0.5,0.5),(0.55,0.45),'dip',{}),
    (st('N5b'),'f11_pocherku_ne_bulo',1.04,1.18,(0.5,0.55),(0.5,0.6),'cut',{}),
    (st('N6'),'f12_zakleila',1.04,1.16,(0.5,0.5),(0.5,0.45),'cut',{}),
    (st('N7'),'f13_shukhliada',1.04,1.18,(0.5,0.55),(0.5,0.6),'cut',{}),
    (st('N7')+2.4,'f13_shukhliada',1.6,1.8,(0.5,0.6),(0.5,0.62),'cut',{}),
    (st('V3'),'f14_chomu',1.04,1.16,(0.5,0.45),(0.5,0.4),'cut',{}),
    (st('L2'),'f15_lukash_povernennia',1.04,1.16,(0.5,0.4),(0.5,0.36),'cut',{}),
    (st('N8'),'f16_pochula',1.04,1.18,(0.5,0.45),(0.5,0.40),'flash',{}),
    (st('N8b'),'f17_adresa',1.04,1.18,(0.5,0.5),(0.5,0.55),'cut',{}),
    (st('N9'),'f18_vpiznala',1.04,1.18,(0.5,0.4),(0.5,0.36),'cut',{'shake':(0.0,0.25)}),
    (st('V4'),'f19_marshrut',1.04,1.16,(0.5,0.5),(0.55,0.48),'cut',{}),
    (st('N10'),'f20_hazeta',1.04,1.16,(0.5,0.5),(0.55,0.45),'cut',{}),
    (st('N10b'),'f21_skrynka_prizvyshche',1.04,1.18,(0.5,0.5),(0.5,0.45),'cut',{}),
    (st('N11'),'f22_vikno',1.04,1.16,(0.5,0.5),(0.55,0.45),'dip',{}),
    (st('N12'),'f23_divchynka',1.04,1.14,(0.5,0.5),(0.5,0.45),'cut',{}),
    (st('N12')+2.6,'f23_divchynka',1.9,2.1,(0.36,0.42),(0.36,0.40),'flash',{}),
    (S['N12']['t1']+0.8,'f27_porozhnie_dzerkalo',1.0,1.12,(0.5,0.5),(0.55,0.47),'dip',{}),
]
QT=S['N12']['t1']+0.9
HL={w:AMBER for w in ['листи','жодного.','скляра.','дзеркало.','кухня.','марічко...','сварки.','вертайся!','вертайся.','почерк.','почерку','шухляду.','«мамі».','надсилала?','повернення.','почула.','адресу.','вулицю.','маршрут.','газету.','чоловікове.','вікно.','дівчинка.','пальті.']}
GLUE={'і','й','а','в','у','на','о','з','до','не','ні','що','про','як','бо','ще','це','ж','ти','він','його','мене','її','вже','уже','кого','кому','від','над','мені','за','туди','собі','—'}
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
    t1=spaced('ДЗЕРКАЛО ПРАВДИ',font(F_UI_SEMI,40),WHITE+(255,),9); t2=spaced('СЕЗОН 3 · СЕРІЯ 2',font(F_UI_SEMI,28),AMBER+(255,),6)
    w=max(t1.width,t2.width)+60; h=t1.height+t2.height+20
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),18,fill=(12,12,14,150))
    im.alpha_composite(t1,((w-t1.width)//2,8)); im.alpha_composite(t2,((w-t2.width)//2,t1.height-6)); return im
PLATE=plate()
QSPR=text_sprite('Кому ти досі не надіслав свого листа?'.split(),font(F_LORA_I,76,'SemiBold'),[WHITE]*5+[AMBER,AMBER],max_w=860)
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
    if t>DUR-1.8: arr*=ease((DUR-0.3-t)/1.5)
    arr=finish(np.clip(arr,0,255).astype(np.uint8),i)
    fr=Image.fromarray(arr).convert('RGBA')
    if 0.3<t<4.0:
        a=min(ease((t-0.3)/0.5),ease((4.0-t)/0.5)); paste_center(fr,PLATE,W/2,250,alpha=a)
    for t0,t1,spr in SUBS:
        if t0<=t<t1:
            p=(t-t0)/0.12; paste_center(fr,spr,W/2,1270,alpha=ease_out(p),scale=0.94+0.06*ease_out(p))
    if t>=QT:
        p=ease_out((t-QT)/0.6); paste_center(fr,QSPR,W/2,1180,alpha=p*min(1,max(0,(DUR-0.3-t)/1.2)))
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
