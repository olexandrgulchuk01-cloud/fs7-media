import os, sys, json, re, subprocess
sys.path.insert(0,'/home/claude/fs7-media/tools/series')
import numpy as np
from PIL import Image, ImageDraw
from common import *
R='/home/claude/work'
J=json.load(open(R+'/sent.json')); S={s['id']:s for s in J['sent']}; DUR=J['dur']
def st(i,lead=0.12): return max(0.0,S[i]['t0']-lead)
# (start, frame, z0, z1, c0, c1, trans, opts)
SH=[(0.0,'f02_divchynka_u_skli',1.10,1.24,(0.5,0.45),(0.56,0.40),'cut',{}),
    (st('N1b'),'f01_hanna_pered_dzerkalom',1.04,1.16,(0.5,0.5),(0.56,0.45),'flash',{}),
    (st('H1'),'f03_hanna_blahaie',1.04,1.16,(0.5,0.38),(0.5,0.35),'cut',{}),
    (st('N2'),'f04_lukash_movchav',1.04,1.14,(0.4,0.45),(0.38,0.42),'cut',{}),
    (st('N3'),'f05_divchynka_s2e7',1.0,1.12,(0.5,0.5),(0.5,0.43),'cut',{}),
    (st('N3b'),'f05_divchynka_s2e7',1.6,1.85,(0.5,0.42),(0.5,0.38),'cut',{}),
    (st('L1'),'f06_lukash_hrikhy',1.04,1.14,(0.45,0.35),(0.45,0.33),'cut',{}),
    (st('N4'),'f07_hanna_pidkhodyt',1.04,1.16,(0.5,0.5),(0.56,0.45),'cut',{}),
    (st('N4b'),'f08_khustka',1.04,1.18,(0.45,0.6),(0.45,0.63),'cut',{}),
    (st('H2'),'f09_olenko',1.04,1.18,(0.5,0.35),(0.5,0.32),'cut',{'shake':(0.0,0.25)}),
    (st('N5',0.4),'f10_yarmarok',1.04,1.16,(0.4,0.5),(0.5,0.48),'dipin',{'mem':1}),
    (st('N5b'),'f11_ruka',1.04,1.18,(0.5,0.6),(0.5,0.63),'cut',{'mem':1}),
    (st('N6'),'f12_obernulasia',1.04,1.16,(0.6,0.5),(0.6,0.45),'cut',{'mem':1,'shake':(0.0,0.3)}),
    (st('N7'),'f13_oholoshennia',1.04,1.14,(0.5,0.45),(0.55,0.42),'cut',{'mem':1}),
    (st('N7b'),'f14_cholovik',1.04,1.12,(0.5,0.5),(0.45,0.5),'cut',{'mem':1}),
    (st('C1'),'f14_cholovik',1.7,1.9,(0.37,0.35),(0.37,0.33),'flash',{'mem':1}),
    (st('N8',0.4),'f15_zaiva_tarilka',1.04,1.16,(0.5,0.6),(0.5,0.55),'dip',{}),
    (st('N9'),'f16_vosmyrichna',1.04,1.16,(0.4,0.45),(0.35,0.42),'cut',{}),
    (st('N9b'),'f16_vosmyrichna',1.6,1.8,(0.31,0.40),(0.31,0.38),'cut',{}),
    (st('H3'),'f17_sonechko',1.04,1.16,(0.5,0.38),(0.5,0.35),'cut',{}),
    (st('L2'),'f18_lukash_sertse',1.04,1.16,(0.45,0.40),(0.45,0.36),'cut',{}),
    (st('H4'),'f19_yarmarok_plach',1.04,1.16,(0.5,0.38),(0.5,0.35),'cut',{}),
    (st('H4')+1.6,'f10_yarmarok',1.3,1.45,(0.3,0.5),(0.3,0.48),'flash',{'mem':1}),
    (st('N10',0.3),'f20_doloni',1.04,1.18,(0.5,0.5),(0.5,0.47),'dip',{}),
    (st('N10b'),'f20_doloni',1.5,1.7,(0.6,0.30),(0.6,0.28),'cut',{}),
    (st('N11'),'f21_inei',1.0,1.14,(0.5,0.5),(0.5,0.46),'cut',{}),
    (st('N12'),'f22_palets',1.04,1.18,(0.5,0.6),(0.48,0.58),'cut',{}),
    (st('N13'),'f23a_napys',1.04,1.20,(0.5,0.55),(0.5,0.56),'flash',{}),
    (st('L3'),'f24_zabraly',1.04,1.16,(0.4,0.40),(0.4,0.36),'cut',{'shake':(0.0,0.3)}),
    (st('N14'),'f23b_adresa',1.3,1.45,(0.5,0.64),(0.5,0.66),'cut',{}),
    (st('N14b'),'f23b_adresa',1.6,1.75,(0.51,0.69),(0.51,0.70),'cut',{}),
    (st('H5'),'f26_sestra',1.04,1.22,(0.5,0.38),(0.5,0.34),'cut',{}),
    (S['H5']['t1']+1.0,'f27_porozhnie_dzerkalo',1.0,1.12,(0.5,0.5),(0.55,0.47),'dip',{}),
]
QT=S['H5']['t1']+1.4
HL={w:AMBER for w in ['доньку','доньку.','дзеркалі','дівчинка','дівчинка.','хустку','оленко','оленко...','калач','калач.','пальта','вберегла','вберегла.','тарілку','тарілку.','восьмирічна','восьмирічна.','сонечко','сонечко?','серці','серці.','ярмарку','ярмарку.','інеєм','зсередини','зсередини.','загубилася','загубилася».','загубилася.','забрали','забрали.','адреса','адреса.','сестра','сестра...']}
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
    t1=spaced('ДЗЕРКАЛО ПРАВДИ',font(F_UI_SEMI,40),WHITE+(255,),9); t2=spaced('СЕЗОН 3 · СЕРІЯ 1',font(F_UI_SEMI,28),AMBER+(255,),6)
    w=max(t1.width,t2.width)+60; h=t1.height+t2.height+20
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),18,fill=(12,12,14,150))
    im.alpha_composite(t1,((w-t1.width)//2,8)); im.alpha_composite(t2,((w-t2.width)//2,t1.height-6)); return im
PLATE=plate()
QSPR=text_sprite('Кому ти досі не можеш пробачити одну мить?'.split(),font(F_LORA_I,76,'SemiBold'),[WHITE]*6+[AMBER,AMBER],max_w=860)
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
