import cv2,numpy as np
S=2; O=cv2.imread('/home/claude/art/base_limpa.png'); H,W=O.shape[:2]
O2=cv2.resize(O,(W*S,H*S),interpolation=cv2.INTER_LANCZOS4)
BODY=[(297,290),(317,272),(350,260),(390,257),(417,260),(430,280),(455,262),(505,254),(580,252),(640,262),(675,277),(692,300),(705,285),(722,260),(750,248),(790,244),(820,260),(832,270),(860,275),(900,277),(940,300),(980,292),(1025,299),(1055,320),(1080,360),(1100,385),(1130,402),(1190,405),(1217,430),(1227,490),(1250,505),(1285,525),(1310,555),(1340,566),(1370,555),(1380,520),(1390,475),(1410,448),(1425,441),(1438,448),(1445,465),(1465,505),(1480,545),(1482,600),(1470,650),(1452,686),(1430,678),(1400,668),(1350,662),(1320,674),(1300,700),(1280,735),(1250,717),(1240,740),(1225,808),(1202,801),(1160,825),(1105,830),(1040,820),(975,815),(915,812),(870,825),(800,832),(770,825),(715,805),(670,790),(650,800),(637,770),(610,740),(580,732),(540,735),(510,750),(482,770),(460,785),(430,807),(375,817),(330,815),(305,797),(250,795),(215,780),(185,735),(170,695),(167,670),(190,662),(215,652),(240,635),(255,615),(300,610),(350,602),(370,570),(402,569),(445,565),(442,510),(430,480),(410,465),(360,460),(335,435),(300,405),(267,375),(250,345),(250,325),(270,305)]
# trechos em que a tinta do contorno é do corpo ou da barbatana: não invadir
KEEP=[[(1230,700),(1330,660),(1470,692),(1470,720),(1300,760),(1300,900),(1215,900),(1202,803)],
 [(1204,803),(1204,900),(200,900),(400,812),(460,788),(482,772),(510,752),(540,737),(580,734),(610,742),(637,772),(650,802),(670,792),(715,807),(770,827),(870,827),(915,814),(975,817),(1040,822),(1105,832),(1160,827)],
 [(30,560),(368,568),(350,600),(300,608),(253,613),(238,633),(213,650),(190,660),(60,660)]]
def poly(ps): 
    m=np.zeros((H*S,W*S),np.uint8)
    cv2.fillPoly(m,[np.int32(np.array(ps)*S)],255,cv2.LINE_AA); return m
b=poly(BODY); keep=np.zeros_like(b)
for k in KEEP: keep|=poly(k)
big=cv2.dilate(b,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*11*S+1,)*2))
mask=np.where(keep>127,b,big)
# cor base: difusão a partir da pele em volta
sm=(W//4,H//4); bl=cv2.GaussianBlur(O,(0,0),5); base=cv2.resize(bl,sm,interpolation=cv2.INTER_AREA).astype(np.float32)
wide=cv2.dilate(b,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*22*S+1,)*2)); wm=cv2.resize(wide,sm,interpolation=cv2.INTER_AREA)>20
known=~wm
def bgr(h): h=h.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)
def dab(x,y,r,c):
    cv2.circle(kk,(int(x/4),int(y/4)),int(r/4),1,-1); 
    base[(kk==1)]=bgr(c); global known
    known=known|(kk==1); kk[:]=0
kk=np.zeros((H//4,W//4),np.uint8)
# âncoras ao longo do lombo, flanco e ventre
for x,y,c in [(320,262,'#5d5880'),(500,244,'#5d5880'),(680,250,'#5d5880'),(860,262,'#5d5880'),(1040,300,'#5d5880'),(1180,390,'#625a86'),(1300,540,'#6a5c8c')]: dab(x,y,10,c)
for x,y,c in [(300,350,'#6d6190'),(470,400,'#7a6799'),(700,420,'#7b6699'),(950,440,'#7b6598'),(1150,520,'#7d6699'),(480,560,'#8a6d9f'),(700,600,'#8c6a9d'),(950,620,'#8b689b'),(1150,650,'#86669a'),(1380,620,'#7f6399'),(1430,540,'#786095')]: dab(x,y,10,c)
for x,y,c in [(180,715,'#dd9696'),(205,750,'#dc9595'),(215,690,'#cd8b95'),(270,775,'#d58f95'),(265,700,'#b9809a'),(340,710,'#a0759b'),(400,790,'#b07795'),(480,740,'#97699a'),(690,760,'#8f6297'),(850,800,'#8d5f94'),(1000,795,'#8d5f94'),(1160,790,'#855c92'),(1280,690,'#74598f')]: dab(x,y,9,c)
f=base.copy(); f[~known]=base[known].mean(0)
for i in range(6000):
    g=cv2.blur(f,(3,3)); f[~known]=g[~known]
F=cv2.resize(f,(W*S,H*S),interpolation=cv2.INTER_CUBIC)
gr=F.mean(2,keepdims=True); F=gr+(F-gr)*.80; F*=np.array([.965,.985,1.03],np.float32)
# textura do Gemini aplicada como variação sobre a cor base
T=cv2.imread('/home/claude/art/pele.jpg'); im_=np.zeros(T.shape[:2],np.uint8); im_[366:402,1172:1212]=255; T=cv2.seamlessClone(T[424:464,1168:1216].copy(),T,np.full((40,48),255,np.uint8),(1192,384),cv2.NORMAL_CLONE)[14:-14,14:-14]; tw=int(1345*S); th=int(tw*T.shape[0]/T.shape[1]); T=cv2.resize(T,(tw,th),interpolation=cv2.INTER_LANCZOS4)
x0=158*S; y0=205*S; pr=max(0,W*S-x0-tw); pb=max(0,H*S-y0-th); full=cv2.copyMakeBorder(T,y0,pb,x0,pr,cv2.BORDER_REFLECT_101)[:H*S,:W*S]
ft=full.astype(np.float32); lo=cv2.GaussianBlur(ft,(0,0),70*S/2)+1; ratio=ft/lo
ratio=np.clip(1+(ratio-1)*1.12,.12,1.9)
R=F*ratio
# volume: luz em cima, sombra no ventre
yy,xx=np.mgrid[0:H*S,0:W*S].astype(np.float32)/S
mid=np.interp(xx[0],[170,300,600,900,1150,1330,1480],[640,540,540,550,590,630,560]); t=(yy-mid)/290
R*= (1.05-.16*np.clip(t,0,1)**1.5)[...,None]
R=np.clip(R,0,255).astype(np.uint8)
# guelras
def curve(x,y,h,bend,wd):
    p=[(x+bend*np.sin(np.pi*u)*1.0-10*u, y+h*u) for u in np.linspace(0,1,60)]; p=np.int32(np.array(p)*S*16)
    lay=R.copy()
    for (a,b_) in zip(p,p[1:]): cv2.line(lay,tuple(int(v) for v in a+[7*S*16//2,0]),tuple(int(v) for v in b_+[7*S*16//2,0]),(92,66,96),7*S,cv2.LINE_AA,4)
    cv2.addWeighted(lay,.45,R,.55,0,R)
    n=len(p)
    for i,(a,b_) in enumerate(zip(p,p[1:])):
        w=max(2,int(wd*S*np.sin(np.pi*(i+1)/n)**.6)); cv2.line(R,tuple(int(v) for v in a),tuple(int(v) for v in b_),(28,16,24),w,cv2.LINE_AA,4)
    for i,(a,b_) in enumerate(zip(p[8:-10],p[9:-9])): cv2.line(R,tuple(int(v) for v in a-[5*S*16,0]),tuple(int(v) for v in b_-[5*S*16,0]),(196,160,184),S,cv2.LINE_AA,4)
for x,y,h in [(478,486,112),(504,474,136),(531,472,140),(558,482,118)]: curve(x,y,h,20,3.4)
a=cv2.GaussianBlur(mask,(0,0),4.0).astype(np.float32)/255
a=np.where(keep>127,np.minimum(cv2.GaussianBlur(b,(0,0),1.2).astype(np.float32)/255,1),a)[...,None]
jaw=np.clip((xx-168)/46,0,1)*1.0; jz=((yy>655)&(xx<240)); jaw=np.where(jz,jaw*jaw*(3-2*jaw),1)
pf=np.zeros_like(O2); PINK=np.array([150,152,224],np.float32)
Rf=R.astype(np.float32); mixp=(PINK*np.clip(1+(ratio-1)*.45,.6,1.25)); Rf=np.where(jz[...,None],mixp*(1-jaw[...,None])+Rf*jaw[...,None],Rf); R=np.clip(Rf,0,255)
out=(R*a+O2*(1-a))
st=np.zeros((H*S,W*S),np.uint8)
for q in ([(905,808),(1035,816),(1054,852),(1010,846),(960,826),(938,834),(898,846)],[(1150,828),(1215,822),(1212,836),(1166,852)],[(838,838),(888,834),(888,884),(842,866)],[(505,790),(585,790),(590,850),(530,852)],[(665,796),(720,806),(738,846),(690,848)]):
    cv2.fillPoly(st,[np.int32(np.array(q)*S)],255,cv2.LINE_AA)
hsv=cv2.cvtColor(O2,cv2.COLOR_BGR2HSV); br=((hsv[...,0]<18)|(hsv[...,0]>158))&(hsv[...,1]>40); sel=cv2.GaussianBlur((st*br).astype(np.uint8),(0,0),1.5).astype(np.float32)[...,None]/255*(1-a)
lum=out.mean(2,keepdims=True); out=out*(1-sel)+np.clip(lum*np.array([1.22,.82,1.02],np.float32),0,255)*sel
out=np.clip(out,0,255).astype(np.uint8)
INK=[([(476,777),(490,763),(510,751),(540,737),(580,733),(610,741),(626,755),(637,772),(650,802)],3.2),([(1282,737),(1290,718),(1303,698),(1320,677),(1335,669),(1352,663)],3.4),([(192,662),(215,652),(238,636),(255,616),(300,611),(348,603),(370,572)],2.0),([(1202,803),(1160,827),(1105,832),(1040,822),(975,817),(915,814)],2.6),([(870,827),(800,834),(770,827),(715,807)],2.4)]
for pts,wd in INK:
    p=np.array(pts,float); t_=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,t_[-1],80); q=np.c_[np.interp(u,t_,p[:,0]),np.interp(u,t_,p[:,1])]; q=np.apply_along_axis(lambda v:np.convolve(np.pad(v,4,'edge'),np.ones(9)/9,'valid'),0,q)
    for i in range(79): cv2.line(out,tuple(int(v*S*16) for v in q[i]),tuple(int(v*S*16) for v in q[i+1]),(26,16,22),max(2,int(wd*S*min(1,.35+min(i,78-i)/14))),cv2.LINE_AA,4)
cv2.imwrite('/home/claude/art/leviata_fora.png',out); cv2.imwrite('/home/claude/mod/fora.jpg',cv2.resize(out,(1536,1024),interpolation=cv2.INTER_AREA))
np.save('/home/claude/mod/mask.npy',mask)
