import sys, textwrap
from PIL import Image, ImageDraw, ImageFont
src,out,label,quote,y0,y1=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],float(sys.argv[5]),float(sys.argv[6])
W,H=1080,1920; IH=1180
im=Image.open(src).convert('RGB')
crop=im.crop((0,int(im.height*y0),im.width,int(im.height*y1)))
r=max(W/crop.width,IH/crop.height); crop=crop.resize((int(crop.width*r)+1,int(crop.height*r)+1),Image.LANCZOS)
crop=crop.crop(((crop.width-W)//2,0,(crop.width-W)//2+W,IH))
can=Image.new('RGB',(W,H),(10,8,6)); can.paste(crop,(0,0))
m=Image.new('L',(W,H),0); md=ImageDraw.Draw(m)
for y in range(H):
    a=0
    if y<300: a=int(190*(1-y/300))
    elif y>IH-420: a=min(255,int(255*((y-(IH-420))/420)))
    md.line([(0,y),(W,y)],fill=a)
can=Image.composite(Image.new('RGB',(W,H),(10,8,6)),can,m)
d=ImageDraw.Draw(can)
F='/usr/share/fonts/opentype/inter/'; G='/usr/share/fonts/truetype/google-fonts/'
f1=ImageFont.truetype(F+'Inter-SemiBold.otf',32)
fq=ImageFont.truetype(G+'Lora-Italic-Variable.ttf',64); 
try: fq.set_variation_by_axes([500])
except Exception: pass
f3=ImageFont.truetype(F+'Inter-Medium.otf',36)
amber=(226,170,92); cream=(244,236,224)
def c(t,f,y,fill):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=fill)
c('F S 7   S T U D I O',f1,130,cream)
d.line([(W/2-50,182),(W/2+50,182)],fill=amber,width=2)
c(label,f1,200,amber)
lines=textwrap.wrap(quote,24)
y=1130
for i,l in enumerate(lines):
    c(l,fq,y,cream if i<len(lines)-1 else amber); y+=86
y+=60
t='Нове відео · дивись у профілі'
w=d.textlength(t,font=f3); x0=(W-w)/2-44
d.rounded_rectangle([x0,y,x0+w+88,y+82],radius=41,outline=amber,width=3)
d.text((x0+44,y+19),t,font=f3,fill=amber)
can.save(out,quality=90)
