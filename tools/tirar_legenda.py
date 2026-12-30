import cv2,numpy as np
S=2; O=cv2.imread('/mnt/user-data/uploads/992a6870-image.jpg').astype(np.float32); H,W=O.shape[:2]
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array([(1232,8),(1503,8),(1503,276),(1488,293),(1232,297)])],255); cv2.ellipse(m,(1212,214),(50,28),0,0,360,255,-1)
lo=cv2.GaussianBlur(O,(0,0),14)
# grão do céu: colcha de retalhos com áreas limpas do próprio mapa
src=[(822,6,150,84),(508,8,58,60),(870,70,120,60),(1090,250,120,46),(20,300,40,60)]
rng=np.random.default_rng(3); det=O-lo; acc=np.zeros_like(O); wt=np.zeros((H,W,1),np.float32)
for _ in range(1500):
    x,y,w,h=src[rng.choice(3,p=[.55,.1,.35])]; s=int(rng.integers(34,min(56,w,h)+1)); a=int(rng.integers(x,x+w-s+1)); b=int(rng.integers(y,y+h-s+1)); p=det[b:b+s,a:a+s]
    if rng.random()<.5: p=p[:,::-1]
    if rng.random()<.5: p=p[::-1]
    X=int(rng.integers(1150,W-s)); Y=int(rng.integers(0,320-s)); k=np.outer(np.hanning(s),np.hanning(s)).astype(np.float32)[...,None]**3+1e-6
    acc[Y:Y+s,X:X+s]+=p*k; wt[Y:Y+s,X:X+s]+=k
grain=acc/np.maximum(wt,1e-6); sd=det[6:90,822:972].std()/max(grain[20:280,1250:1490].std(),1e-3); grain*=min(sd,2.2)*.85
# tom de fundo: difusão a partir da borda
f=cv2.resize(cv2.GaussianBlur(O,(0,0),4),(W//4,H//4),interpolation=cv2.INTER_AREA); big=cv2.dilate(m,np.ones((23,23),np.uint8)); k=cv2.resize(big,(W//4,H//4),interpolation=cv2.INTER_AREA)>10
sky=np.median(O[6:90,822:972].reshape(-1,3),0); fin=np.zeros((H,W),np.uint8); cv2.fillPoly(fin,[np.array([(1440,282),(1535,268),(1535,345),(1440,345)])],255); k|=cv2.resize(fin,(W//4,H//4))>10; f[k]=sky; f[0:2,300:380]=sky; k[0:2,300:380]=False
for _ in range(4000): g=cv2.blur(f,(3,3)); f[k]=g[k]
bg=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC)
n=cv2.resize(rng.normal(0,1,(H//40+1,W//40+1)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*3.2
R=np.clip(bg+grain+n,0,255)
a=cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7),np.uint8)),(0,0),4).astype(np.float32)[...,None]/255; a[cv2.dilate(m,np.ones((3,3),np.uint8))>0]=1
TL=(cv2.fillPoly(np.zeros((H,W),np.uint8),[np.array([(1486,300),(1500,291),(1524,284),(1530,300)])],255)>0)[...,None]; a=np.where(TL,0,a)
out=np.clip(R*a+O*(1-a),0,255).astype(np.uint8); cl=out[28:122,995:1220][:,::-1].copy(); cl=cv2.resize(cl,None,fx=.86,fy=.86,interpolation=cv2.INTER_AREA); cm=np.zeros(cl.shape[:2],np.uint8)
hsv=cv2.cvtColor(cl,cv2.COLOR_BGR2HSV); warm=((hsv[...,0]<30)&(hsv[...,1]>55)&(hsv[...,2]>190)).astype(np.uint8); kk_,lb,stt,_=cv2.connectedComponentsWithStats(warm); warm=(lb==1+np.argmax(stt[1:,4])).astype(np.uint8); warm=cv2.morphologyEx(warm,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); ca=cv2.GaussianBlur(cv2.dilate(warm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(np.float32),(0,0),.8)[...,None]
yy,xx=96,1268; r=out[yy:yy+cl.shape[0],xx:xx+cl.shape[1]]; r[:]=np.clip(cl*ca+r*(1-ca),0,255).astype(np.uint8)
cv2.imwrite('/home/claude/art/base_sem_legenda.png',out)
cv2.imwrite('sl.jpg',out[0:470,760:1536])
