# une6.py CARPETA_PNG [cuadros] : escena 6 (3D con fondo transparente) sobre la toma real de Avril, con cambio de foco como lente de verdad
import sys,os; os.environ['OPENCV_NUM_THREADS']='1'
import cv2 as cv,numpy as np
from multiprocessing import Pool
P=sys.argv[1]; O=os.environ.get('SAL','/root/w/cg/e6'); os.makedirs(O,exist_ok=True)
s=lambda f,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(f-a)/(b-a))))
def fondo(f):
    a=f+310 if f>=135 else round(445-(135-f)*.25); im=cv.imread(f'/root/w/A/{a:05d}.jpg').astype('f')/255; t=s(f,150,225)
    W=720; H=1280; cx=535+45*t; y=150+70*t; x=cx-W/2; z=1080/W
    M=np.float32([[z,0,-x*z],[0,z,-y*z]]); im=cv.warpAffine(im,M,(1080,1920),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    r=70*(1-s(f,132,174)); lin=im.clip(0,1)**2.2
    if r>.7:
        k=max(1,int(r//12)+1) if r>12 else 1; q=cv.resize(lin,(1080//k,1920//k),interpolation=cv.INTER_AREA) if k>1 else lin; rr=r/k; n=int(np.ceil(rr))
        yy,xx=np.mgrid[-n:n+1,-n:n+1]; d=np.clip(rr+.5-np.hypot(xx,yy),0,1).astype('f'); d/=d.sum(); q=cv.filter2D(q,-1,d,borderType=cv.BORDER_REPLICATE)
        lin=cv.resize(q,(1080,1920),interpolation=cv.INTER_CUBIC) if k>1 else q
        lin=cv.GaussianBlur(lin,(0,0),max(.4,k*.9))
    im=lin.clip(0,1)**(1/2.2)*255
    if r<=.7: im=cv.addWeighted(im,1.18,cv.GaussianBlur(im,(0,0),1.5),-.18,0)
    return im
def uno(f):
    c=[p for p in (f'{P}/{f:04d}.png',f'{P}/c_{f:04d}.png') if os.path.exists(p)][0]; c=cv.imread(c,-1); c=c.astype('f')/(257 if c.dtype==np.uint16 else 1); h,w=c.shape[:2]; b=fondo(f)
    if w!=1080: b=cv.resize(b,(w,h),interpolation=cv.INTER_AREA)
    a=c[...,3:]/255; o=c[...,:3]*a+b*(1-a); o+=np.random.default_rng(f).normal(0,1.3,o.shape[:2]).astype('f')[...,None]
    cv.imwrite(f'{O}/{f:04d}.png',o.clip(0,255).astype(np.uint8),[cv.IMWRITE_PNG_COMPRESSION,2])
if __name__=='__main__':
    L=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(1,235)
    with Pool(4) as p: p.map(uno,L,4)
