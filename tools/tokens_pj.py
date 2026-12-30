"""Token redonda de cada personagem pronto: anel na cor dele e a cabeça passando por cima da borda."""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFilter
import numpy as np, personagens as P
ART='/home/claude/art'; OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets')
# centro e raio do recorte na arte de 864x1152
C={'novelo':(430,262,245),'tibia':(435,270,235),'filomeno':(470,335,290),'salvia':(480,385,290),'tonho':(450,270,235),'alfinete':(465,320,245),'esporadica':(425,335,290),'guiche':(395,320,275),'cubiculo':(330,440,300),'casimiro':(445,300,265)}
JAN={'tonho':(80,81),'salvia':(38,130)}   # onde a figura pode passar por cima do anel (graus)
APAGA={'tibia':(0,0,262,420),'casimiro':(0,0,245,640)}   # pedaços soltos que sobrariam no recorte
S=1024; R=430; CX,CY=512,560
for p in P.PJ:
    k=p['k']; im=Image.open(f'{ART}/pj-{k}-inteiro.png'); x,y,r=C[k]; z=R/r; j0,j1=JAN.get(k,(38,142))
    if k in APAGA: im.paste((0,0,0,0),APAGA[k])
    big=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS); lay=Image.new('RGBA',(S,S)); lay.paste(big,(round(CX-x*z),round(CY-y*z)))
    cor=tuple(int(p['cor'][i:i+2],16) for i in(1,3,5)); esc=tuple(int(c*.45) for c in cor); cla=tuple(int(c+(255-c)*.62) for c in cor)
    Y,X=np.mgrid[0:S,0:S]; d=np.hypot(X-CX,Y-CY)
    t=np.clip(d/R,0,1)[...,None]; bg=np.array(cla)*(1-t**2)+np.array(cor)*(t**2); disc=Image.fromarray(np.dstack([bg,(d<R)*255]).astype('uint8'),'RGBA')
    out=Image.new('RGBA',(S,S)); out.alpha_composite(disc)
    a=np.asarray(lay).copy(); m=np.clip(R-8-d,0,1); dentro=a.copy(); dentro[...,3]=(a[...,3]*m).astype('uint8'); out.alpha_composite(Image.fromarray(dentro))
    anel=Image.new('RGBA',(S,S)); dr=ImageDraw.Draw(anel); el=lambda q:(CX-q,CY-q,CX+q,CY+q)
    dr.ellipse(el(R+22),outline=(24,16,28,255),width=52); dr.ellipse(el(R+14),outline=cor+(255,),width=36); dr.ellipse(el(R+14),outline=esc+(255,),width=5)
    n=44
    for i in range(n):
        g=360/n; dr.arc(el(R),i*g,i*g+g*.55,fill=(250,238,212,255),width=7)
    out.alpha_composite(anel)
    # por cima do anel: só a parte de cima da figura, dentro de uma faixa central
    ang=np.degrees(np.arctan2(CY-Y,X-CX)); w=np.clip((np.minimum(ang-j0,j1-ang))/6,0,1)*(Y<CY); lim=np.clip((R+(300 if k=='salvia' else 118)-d)/8,0,1)
    top=a.copy(); top[...,3]=(a[...,3]*w*lim).astype('uint8'); out.alpha_composite(Image.fromarray(top))
    out.resize((512,512),Image.LANCZOS).save(f'{OUT}/tokens/pj-{k}.webp',quality=90,method=6)
    Image.open(f'{ART}/pj-{k}.png').save(f'{OUT}/retratos/pj-{k}.webp',quality=90,method=6)
