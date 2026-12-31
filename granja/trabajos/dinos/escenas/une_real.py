"""Unir PNG RGBA de Cycles y JPEG de cámara. Requiere numpy y opencv.
python escenas/une_real.py 1 directorio_png directorio_destino --base /ruta/trabajo3d
Los PNG se numeran desde 1. Para un solo cuadro se puede llamar unir(e,f,rgba).
"""
import argparse,sys
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D))
import geo,geoH
W=D.parents[3]/'trabajo3d'
TAKES={1:('H',78,190),5:('A',96,125),7:('A',545,96)}
def placa(e,f,base=W):
    letter,a,_=TAKES[e]
    return Path(base)/letter/('%05d.jpg'%(a+f-1))
def fade(e,f):
    a,b={1:(3,8),5:(2,7),7:(92,96)}[e]
    t=np.clip((f-a)/(b-a),0,1)
    return (1-t if e==7 else t)
def blur(a,r):
    return cv.GaussianBlur(a,(0,0),max(.05,r))
@lru_cache(maxsize=6)
def inverse(letter,w,h):
    g=geoH if letter=='H' else geo
    q=np.stack(np.meshgrid(np.arange(w,dtype='f')+.5,np.arange(h,dtype='f')+.5),-1)
    t=cv.undistortPoints((q*(1080/w)).reshape(-1,1,2),g.K,g.D,P=g.K).reshape(h,w,2)
    return t*w/1080-.5
@lru_cache(maxsize=2)
def cloud(letter):
    # Contornos de las mallas reales en el marco métrico del plato.
    g=geoH if letter=='H' else geo
    z=np.load(D/('mallasH.npz' if letter=='H' else 'mallas.npz'))
    ux=np.cross([0,1,g.co[1]],[-g.co[0],-g.co[1],1.]);ux/=np.linalg.norm(ux)
    uz=np.r_[-g.co[:2],1.];uz/=np.linalg.norm(uz)
    basis=np.array((ux,np.cross(uz,ux),uz))
    return [(z['v%d'%i][::6]+[0,0,.62])@basis+[0,0,g.co[2]] for i in ((5,6) if letter=='H' else (1,2,3,4))]
def poly(shape,p):
    m=np.zeros(shape,np.uint8)
    cv.fillPoly(m,[np.rint(p).astype('int32')],255)
    return m
def grow(m,r):
    r=max(1,int(round(r)));return cv.dilate(m,cv.getStructuringElement(cv.MORPH_ELLIPSE,(2*r+1,)*2))
def foam(src,letter,n):
    h,w=src.shape[:2];s=w/1080;g=geoH if letter=='H' else geo
    def project(xy,z=0):
        x,y=np.asarray(xy).T;return g.proj(np.c_[x,y,g.floor(x,y)+z],n)*s-.5
    def plate(xy,z=0):return poly((h,w),project(xy,z))
    p=project([(0,0),(1,0),(0,-1)])
    unit=np.linalg.norm(p[1]-p[0]);mask=np.zeros((h,w),np.uint8)
    for m in cloud(letter):
        q=g.proj(m,n)*s-.5
        cv.fillConvexPoly(mask,cv.convexHull(np.int32(np.rint(q))),255)
    ang=np.arange(64)*np.pi/32
    ring=plate(np.c_[np.cos(ang)*9.25,np.sin(ang)*9.25])
    # El soporte calculado acota también el área a borrar en cada fotograma.
    b,gc,r=cv.split(src.astype('f'))
    brown=((r-b>36)&(gc-b>8))&(grow(mask,unit*.32+1)>0)
    mask=np.maximum(mask,brown.astype(np.uint8)*255)
    wide=grow(mask,.39*unit+1.2)
    valid=(ring>0)&(wide==0)&(r-b<32)&(b>118)&(r-b>-10)
    # Reconstrucción de la luz por pirámide normalizada. Se omite la sombra de contacto vieja.
    wh=(max(10,round(w*min(.5,4/unit))),max(18,round(h*min(.5,4/unit))))
    small=cv.resize(np.dstack((src,np.ones((h,w),'f')))*valid[...,None],wh,interpolation=cv.INTER_AREA)
    pyr=[small]
    while min(pyr[-1].shape[:2])>=3:pyr.append(cv.pyrDown(pyr[-1]))
    light=np.full((1,1,3),[195,204,212],np.float32)
    for j in pyr[::-1]:
        a=cv.resize(light,(j.shape[1],j.shape[0]))
        light=(j[:,:,:3]+a*.08)/(j[:,:,3:]+.08)
    fill=cv.resize(blur(light,1.45),(w,h),interpolation=cv.INTER_CUBIC)
    # Recuperar el grano, anclado al plato, con un retazo limpio del propio cuadro.
    hp=gc-blur(gc,max(.8,unit*.045))
    corners=np.float32([[-1,1],[1,1],[1,-1],[-1,-1]])
    def tile(x,y,d):
        return np.float32(project(corners*d+[x,y]))
    candidates=[(-2.4,2.9,1.48),(-1.6,5,1.25),(2.3,-4.6,1.1)] if letter=='H' else [(2.2,-6.55,1.08),(4.9,-4.63,.91),(.15,3.5,.76),(1.35,-6.3,.91)]
    def quality(t):
        m=cv.warpPerspective(valid.astype('uint8'),cv.getPerspectiveTransform(tile(*t),corners*10+10),(20,20),flags=cv.INTER_NEAREST)
        return m.mean()
    x,y,d=max(candidates,key=quality)
    l=max(6,int(d*unit));sq=(corners+1)*l
    patch=cv.warpPerspective(hp.clip(-18,23),cv.getPerspectiveTransform(tile(x,y,d),sq),(2*l,2*l))
    grain=cv.warpPerspective(patch,cv.getPerspectiveTransform(sq,tile(0,0,d)),(w,h),borderMode=cv.BORDER_REFLECT_101)
    # Conservar el contraste tras las dos interpolaciones y evitar el repetido de la tesela.
    sigma=np.std(hp[valid]) if valid.any() else 3
    gain=np.clip(sigma/max(.25,np.std(grain)),1,3)
    fill+=grain[:,:,None]*gain*.94
    feather=blur((grow(mask,unit*.24+1)>.5).astype('f'),.07*unit+.44)
    protect=np.zeros((h,w),'f')
    if letter=='A':
        # La cubeta crema y la cuchara quedan delante. Nunca incluir su borde en la muestra blanca.
        protect=blur((plate([(-9,-5),(-1.34,-5),(-1.55,1.5),(-1.79,6),(-8,7)],.7)>0).astype('f'),max(.42,1.6*s))
    return src+(fill-src)*feather[...,None],protect,unit
def unir(e,f,rgba,base=W):
    letter,a,count=TAKES[e];n=a+f-1
    h,w=rgba.shape[:2]
    src=cv.imread(str(placa(e,f,base)))
    if src is None:raise FileNotFoundError(placa(e,f,base))
    if (w,h)!=(1080,1920):src=cv.resize(src,(w,h),interpolation=cv.INTER_AREA)
    v=fade(e,f)
    if v<=0:return src
    clean,protect,unit=foam(src,letter,n)
    if e in (5,7):
        # La salsa y el reflejo de la pared tienen el color del empanizado.
        # Conservar la esquina real allí donde antes la rozaba la cola.
        xc,yc=geo.proj([[-1.75,-1.10,geo.floor(-1.75,-1.10)+2.10]],n)[0]*w/1080-.5
        y0=max(0,int(yc-3.2*unit));y1=min(h,int(yc+3.4*unit))
        x0=max(0,int(xc-1.25*unit));x1=min(w,int(xc+1.3*unit))
        if x0<x1 and y0<y1:
            t=(np.arange(y0,y1)-yc)/unit
            if e==7:
                # Trayectoria de la arista exterior medida sobre la toma A.
                borde=np.interp(f,[1,17,39,48,67,86,96],[.64,.66,.735,.74,.69,.73,.72])
                borde=borde-np.interp(t,[-2.35,-.55,-.32,0,.4,1.6,2.6],[.13,0,0,.10,.16,.24,.33])
            else:
                borde=np.interp(f,[1,26,66,88,105,115,125],[.82,.85,.85,.79,.72,.665,.57])
                borde=borde-np.interp(t,[-2.35,-1.2,-.65,1.6],[.17,.05,0,0])
            dist=xc+unit*borde[:,None]-np.arange(x0,x1)[None,:]
            mask=(np.clip(dist+.5,0,1)*np.interp(t,[-3.1,-2,2.3,3.3],[0,1,1,0])[:,None]).astype('f')
            np.maximum(protect[y0:y1,x0:x1],blur(mask,max(.55,.036*unit)),out=protect[y0:y1,x0:x1])
    # El PNG de Blender tiene alfa recto. Filtrar y distorsionar en premultiplicado.
    x=rgba.astype('f')/(65535 if rgba.dtype==np.uint16 else 255)
    x[:,:,:3]*=x[:,:,3:]
    x=cv.remap(x,inverse(letter,w,h),None,cv.INTER_LINEAR)
    # La ampliación óptica de E7 agranda también el filtro de integración.
    # Compensar solo sobre los actores, antes de volver a poner la toma real.
    r=.84 if e==1 else 1.05
    if e==7:
        u=np.clip((f-18)/32,0,1)
        r/=(3.16-1.86*u*u*(3-2*u))
    x=blur(x,max(.3,w/1080*r))
    alpha=x[:,:,3:]
    # Mantener la textura de la penumbra del teléfono cuando cruza el borde inferior.
    shade=(np.clip(clean[:,:,1:2]/199,.57,1) if e==1 else 1.)
    gr=np.random.default_rng(n).normal(0,.95,(h,w,1)).astype('f')
    opacity=np.clip(alpha,0,1)
    penumbra=(1-opacity)**.62-(1-opacity)
    new=clean*(1-opacity+penumbra*.77*np.clip(1-x[:,:,2:3]*5,0,1))+x[:,:,:3]*255*shade+gr*alpha
    # Fuera de la proyección del plato no se retoca imagen real.
    g=geoH if letter=='H' else geo
    top=g.proj([[0,8,g.floor(0,8)+5]],n)[0,1]*w/1080
    protect[:max(0,int(top)-2)]=1
    res=np.clip(np.rint(src+(new-src)*(v*(1-protect))[:,:,None]),0,255).astype('uint8')
    if e==1 and 7<f<119:
        # Reencuadre óptico del plano COMPLETO. Salir de Bella antes de H96.
        u=min(1,(f-7)/12,(119-f)/68)
        z=1+1.18*u*u*(3-2*u)
        res=cv.warpAffine(res,np.float32([[z,0,-.012*w*(z-1)],[0,z,-.997*h*(z-1)]]),(w,h),flags=cv.INTER_CUBIC)
    return res
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('escena',type=int,choices=TAKES);arg.add_argument('png',type=Path);arg.add_argument('destino',type=Path)
    arg.add_argument('--base',type=Path,default=W);arg.add_argument('--desde',type=int,default=1);arg.add_argument('--hasta',type=int)
    a=arg.parse_args();a.destino.mkdir(exist_ok=True,parents=True)
    if a.png.resolve()==a.destino.resolve():raise ValueError('Separar los PNG de la salida')
    for f in range(a.desde,(a.hasta or TAKES[a.escena][2])+1):
        p=next((a.png/('%0*d.png'%(j,f)) for j in (4,5,6,1) if (a.png/('%0*d.png'%(j,f))).exists()),None)
        if not p:raise FileNotFoundError(f)
        if not cv.imwrite(str(a.destino/('%05d.png'%f)),unir(a.escena,f,cv.imread(str(p),-1),a.base)):raise IOError(f)
if __name__=='__main__':main()
