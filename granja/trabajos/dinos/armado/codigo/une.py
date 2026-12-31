# une.py : 3D de la granja + video real, en paralelo. uso: python mont/une.py N CARPETA_PNG  -> /root/w/cg/eN/0001.png ...
import sys,os; os.environ['OPENCV_NUM_THREADS']='1'
from multiprocessing import Pool
D='/home/claude/granja-de-renders/granja/trabajos/dinos/'; sys.path[:0]=[D,D+'escenas','/root/w/mont']
import cv2 as cv,numpy as np,une_real as U
from pathlib import Path
def grano(p,l,d,wh,M):
    # Grano del plato sin espejos: pedazos al azar (siempre los mismos, pegados al plato) mezclados sin perder contraste
    n=7*l; g=np.zeros((n+l,n+l),'f'); w2=np.zeros_like(g); b=l; w=np.hanning(b+2)[1:-1].astype('f'); w=np.outer(w,w); r=np.random.default_rng(5); h=b//2
    for i in range(15):
        for j in range(15):
            y,x=i*h,j*h; q=r.random(2); oy,ox=int(q[0]*(l-1)),int(q[1]*(l-1))
            if y+b<=n+l and x+b<=n+l: t=p[oy:oy+b,ox:ox+b]; g[y:y+b,x:x+b]+=t*w; w2[y:y+b,x:x+b]+=w*w
    g/=np.sqrt(np.maximum(w2,.02)); return cv.warpPerspective(g[:n,:n],M(0),wh)
N=int(sys.argv[1]); P=sys.argv[2]; O=os.environ.get('SAL',f'/root/w/cg/e{N}'); os.makedirs(O,exist_ok=True); B=Path('/root/w')
# E1 arranca 14 cuadros antes (el rugido completo, H 64) y termina en el 178, cuando salen corriendo; el acercamiento espera a que Bella acabe de rugir
R={1:(-13,178),5:(1,125),7:(1,96)}[N]
if N==1:
    s=open(D+'escenas/une_real.py').read(); s=s.replace("if e==1 and 7<f<119:","if e==1 and 21<f<119:").replace("u=min(1,(f-7)/12,(119-f)/68)","u=min(1,(f-21)/16,(119-f)/68)"); assert '(f-21)/16' in s
    a="    grain=cv.warpPerspective(patch,cv.getPerspectiveTransform(sq,tile(0,0,d)),(w,h),borderMode=cv.BORDER_REFLECT_101)"; assert a in s
    s=s.replace(a,"    grain=grano(patch,l,d,(w,h),lambda k:cv.getPerspectiveTransform((corners+1)*l*3.5,tile(0,0,d*3.5)))")
    a="(b>118)"; assert a in s; s=s.replace(a,"(b>(118 if n<222 else 66))")
    a="fill+=grain[:,:,None]*gain*.94"; assert a in s; s=s.replace(a,"fill+=grain[:,:,None]*gain*.94*np.clip(fill[:,:,1:2]/185,.2,1)**2.2")
    s=s.replace("Path(__file__).resolve().parents[1]","Path('%s')"%D); g={'grano':grano,'__name__':'u','__file__':D+'escenas/une_real.py'}; exec(compile(s,'une_e1','exec'),g); unir=g['unir']
else:
    s=open(D+'escenas/une_real.py').read().replace("Path(__file__).resolve().parents[1]","Path('%s')"%D)
    a="    return src+(fill-src)*feather[...,None],protect,unit"; assert a in s
    # la cola del T. rex real asoma sobre el borde de la cajita: borrarla también ahí
    s=s.replace(a,"    if letter=='A':\n        rest=((r-b>62)&(gc-b>24)&(grow(mask,unit*.30+1)>0)).astype('u1'); rest=blur((grow(rest*255,unit*.10+1)>0).astype('f'),.04*unit+.4); protect=protect*(1-rest)\n"+a)
    g={'__name__':'u','__file__':D+'escenas/une_real.py'}; exec(compile(s,'une_a','exec'),g); unir=g['unir']
from plan import reen7
def reencuadre(im,f): return reen7(im,f) if N==7 else im
COL={1:(.80,1.0,1.02),5:(.76,1.03,1.01),7:(.86,1.18,1.17)}[N]
def leer(q):
    x=cv.imread(q,-1); x=x.astype('f')/(257 if x.dtype==np.uint16 else 1); x[...,:3]=np.minimum(x[...,:3]*np.array(COL,'f'),255); return x.clip(0,255).astype(np.uint8)
def uno(f):
    o=f'{O}/{f-R[0]+1:04d}.png'
    if f<1: im=cv.imread(str(U.placa(N,f,B))); im=cv.resize(im,(1080,1920)) if im.shape[1]!=1080 else im
    else:
        q=[p for p in (f'{P}/{f:04d}.png',f'{P}/c_{f:04d}.png',f'{P}/{f:05d}.png') if os.path.exists(p)][0]; im=reencuadre(unir(N,f,leer(q),B),f)
    cv.imwrite(o,im,[cv.IMWRITE_PNG_COMPRESSION,2])
if __name__=='__main__':
    L=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else range(R[0],R[1]+1)
    with Pool(4) as p: p.map(uno,L,4)
    print(N,len(list(L)))
