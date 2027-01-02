from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np
P='fnt/package/files/marck-script-%s-400-normal.woff2'
for k in('cyrillic','latin'):
    f=TTFont(P%k); f.flavor=None; f.save(f'ms_{k}.ttf')
cm=TTFont('ms_cyrillic.ttf').getBestCmap()
def text(lines,sz,W,H,lh):
    fc,fl=[ImageFont.truetype(f'ms_{k}.ttf',sz) for k in('cyrillic','latin')]
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        x=20
        for c in l:
            f=fc if ord(c) in cm and c!=' ' else fl
            d.text((x,20+sz+i*lh),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)
    return im
def put(src,dst,lines,O,U,V,sz,W,H,lh,op=.8,col=(38,36,70)):
    im=Image.open(src).convert('RGB'); k=im.width/510
    O,U,V=[np.array(a,float)*k for a in(O,U,V)]
    t=text(lines,sz,W,H,lh)
    M=np.array([[U[0]/W,V[0]/H,O[0]],[U[1]/W,V[1]/H,O[1]],[0,0,1]]); I=np.linalg.inv(M)
    a=t.transform(im.size,Image.AFFINE,tuple(I[:2].flatten()),Image.BICUBIC).filter(ImageFilter.GaussianBlur(.9))
    a=np.asarray(a)[...,None]/255*op; x=np.asarray(im).astype(float); x=x*(1-a)+x*np.array(col)/255*a
    Image.fromarray(x.astype(np.uint8)).save(dst,quality=95)
put('frames/f19_obkladynka.jpg','frames/f19t.jpg',['Садова, 7','субота, 9:00'],(278,550),(92,-51),(36,38),150,720,400,155,.9,(40,30,30))
put('frames/f10_zoshyt.jpg','frames/f15t.jpg',['Мамо, холодець','у тебе завжди','виходив.','У мене — ні.','Приїдь,','навчи.'],(305,532),(160,-60),(122,150),120,1000,980,150,.88)
put('frames/f17_mamyne.jpg','frames/f17t.jpg',['Мамине'],(108,629),(118,-43),(20,46),150,620,230,150,.9)
S=Image.new('RGB',(1500,760))
for i,(f,b) in enumerate((('f19t',(700,1350,1350,1900)),('f15t',(800,1350,1530,2250)),('f17t',(150,1650,1000,2300)))):
    S.paste(Image.open(f'frames/{f}.jpg').crop(b).resize((500,int(500*(b[3]-b[1])/(b[2]-b[0])))),(i*500,0))
S.save('o.jpg')
