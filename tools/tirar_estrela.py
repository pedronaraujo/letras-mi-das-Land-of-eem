import cv2,numpy as np
P='/home/claude/art/base_sem_legenda.png'; O=cv2.imread(P); H,W=O.shape[:2]; rng=np.random.default_rng(5)
star=np.zeros((H,W),np.uint8); cv2.fillPoly(star,[np.array([(164,580),(173,601),(194,602),(180,618),(186,641),(164,631),(143,641),(148,619),(135,603),(155,601)])],255); star=cv2.dilate(star,np.ones((7,7),np.uint8))
out=O.astype(np.float32)
def fill(mask,y0,y1,x0,x1):
    c=out[y0:y1,x0:x1]; m=mask[y0:y1,x0:x1]>0; f=c.copy(); f[m]=c[~m].mean(0)
    for _ in range(3000): g=cv2.blur(f,(3,3)); f[m]=g[m]
    n=cv2.GaussianBlur(rng.normal(0,1,f.shape[:2]).astype(np.float32),(0,0),1.1)*9+cv2.resize(rng.normal(0,1,(f.shape[0]//6+1,f.shape[1]//16+1)).astype(np.float32),(f.shape[1],f.shape[0]),interpolation=cv2.INTER_CUBIC)*4
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]; a[m]=1
    out[y0:y1,x0:x1]=np.where(a>0,(f+n[...,None])*a+c*(1-a),c)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# brilho alaranjado na carne: volta ao tom vinho
g=np.exp(-(((xx-164)/38)**2+((yy-602)/26)**2)); g[yy>619]=0; tgt=np.array([66,36,138],np.float32); lum=out.mean(2,keepdims=True); rec=tgt*(lum/80)*.92
out=out*(1-(g*.8)[...,None])+rec*(g*.8)[...,None]
fill(star,560,619,120,216)
lip=np.zeros((H,W),np.uint8); cv2.ellipse(lip,(161,640),(62,13),0,0,360,255,-1); lip|=star; lip[655:]=0
fill(lip,622,655,84,234)
out=np.clip(out,0,255).astype(np.uint8)
S4=16
def ink(pts,w,c=(20,10,24)):
    p=np.array(pts,float); u=np.linspace(0,1,60); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t/=t[-1]; q=np.c_[np.interp(u,t,p[:,0]),np.interp(u,t,p[:,1])]; k=np.ones(11)/11; q=np.c_[np.convolve(np.pad(q[:,0],5,'edge'),k,'valid'),np.convolve(np.pad(q[:,1],5,'edge'),k,'valid')]
    big=cv2.resize(out,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC) if False else out
    for i in range(59): cv2.line(big,tuple(int(v*S4) for v in q[i]),tuple(int(v*S4) for v in q[i+1]),c,max(1,int(round(w*min(1,.4+min(i,58-i)/12)))),cv2.LINE_AA,4)
cv2.line(out,(126*S4,int(620.6*S4)),(202*S4,int(619.6*S4)),(20,10,24),2,cv2.LINE_AA,4)
ink([(146,574),(149,588),(155,603),(163,616)],1.4,(40,16,56)); ink([(161,570),(166,584),(174,599),(185,613)],1.4,(40,16,56)); ink([(133,600),(139,610),(147,617)],1.2,(40,16,56))
for a,b in(((112,634),(130,632)),((150,640),(176,638)),((186,632),(204,634))): ink([a,((a[0]+b[0])/2,a[1]+1),b],1,(92,88,160))
cv2.imwrite('/home/claude/art/base_limpa.png',out); cv2.imwrite('st2.jpg',cv2.resize(out[480:690,30:330],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
