#!/usr/bin/env python3
"""Reel 1 Real Good «cocine 3 horas»: arma la imagen SIN letras ni sonido.
uso: montaje.py salida.mp4 [desde hasta]   (cuadros del reel, a 60)"""
import cv2, numpy as np, sys, os, json, subprocess, functools
from scipy.interpolate import PchipInterpolator as Pch
from concurrent.futures import ThreadPoolExecutor
R='/root/w/'; FPS=60; W,H=1080,1920; DY=190
ESC={1:'1_explota',2:'2_pasta',3:'3_salsa',4:'4_queso',5:'5_guantes',6:'6_pollo'}
K=5                                   # cuadros intermedios por cuadro original
def P(e,f): return (e-1)*119+f        # posicion en la toma continua 1..5
# (segundo del reel, escena, cuadro de 24)
RITMO=[(0,1,12),(.35,1,34),(.65,1,50),(1.35,1,80),(1.95,2,14),(2.30,2,20),(2.44,2,26),(2.62,2,32),(2.86,2,41),(3.15,2,54),(3.95,2,84),
 (4.15,3,13),(4.32,3,24),(4.62,3,40),(4.87,3,49),(5.22,3,62),(5.72,3,84),(5.95,4,14),(6.15,4,25),(6.47,4,34),(6.75,4,44),(7.2,4,58),(7.99,4,84),
 (8.2,5,12),(8.44,5,25),(8.82,5,45),(8.96,5,54),(9.12,5,68),(9.65,5,88)]
CONG=(9.65,11.05); REB3D=(11.05,11.80); REBR=(11.80,12.30)
r=np.array([(t,P(e,f)) for t,e,f in RITMO],float); pos=Pch(r[:,0],r[:,1])
def suave(x): return x*x*(3-2*x)
@functools.lru_cache(160)
def png(e,i): return cv2.imread(f'{R}f120/{ESC[e]}/{i:04d}.jpg')
def escena(e,f): 
    f=min(max(f,0),119); return png(e,int(round(f*K)))
def continua(p):
    p=min(max(p,0),595); e=min(int(p//119)+1,5); return escena(e,p-(e-1)*119)
# la camara baja y sube con los golpes: deja libre la pared para el titulo y los subtitulos
_dy=[(0,150),(1.95,150),(2.32,0),(4.50,0),(4.80,150),(5.80,150),(6.08,0),(6.42,0),(6.62,150),(7.95,150),(8.18,0),(40,0)]
def DYt(t):
    for (t0,a),(t1,b) in zip(_dy,_dy[1:]):
        if t0<=t<=t1: return a+(b-a)*suave((t-t0)/(t1-t0))
    return 0
LIMPIO={1:(1,0),2:(2,90),3:(3,90),4:(4,70),5:(5,100)}
PEND=-1/6
@functools.lru_cache(8)
def limpio(e): return escena(*LIMPIO[e])[:160].copy()
def tira(im,e,dy):
    """franja de arriba: persiana limpia reflejada; lo que cruza el borde sigue en su propia direccion"""
    n=96; idx=np.arange(dy,0,-1)-1; m=idx%(2*n); m=np.where(m<n,m,2*n-1-m)
    base=limpio(e); ext=np.empty((dy,W,3),np.uint8)
    for i,r in enumerate(m):                     # el marco inclinado de la ventana sigue recto
        q=(dy-i+r)*PEND; M=np.float32([[1,0,-q],[0,1,0]]); ext[i]=cv2.warpAffine(base[r:r+1],M,(W,1),flags=1,borderMode=1)[0]
    d=np.abs(im[:44].astype(np.int16)-base[:44]).max(2); k=cv2.morphologyEx((d>34).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    def tramos(f):
        z=np.flatnonzero(np.diff(np.r_[0,f,0])); return list(zip(z[::2],z[1::2]))
    for x0,x1 in tramos(k[2]):
        if x1-x0<5: continue
        c=(x0+x1)/2; otros=[(abs((u+v)/2-c),(u+v)/2) for u,v in tramos(k[40]) if v-u>=5 and abs((v-u)-(x1-x0))<.6*(x1-x0)+12]
        if x1-x0<60 and not(otros and min(otros)[0]<90): continue      # migajas sueltas: no estirarlas
        sl=(c-min(otros)[1])/38 if otros and min(otros)[0]<90 else 0
        x0=max(x0-3,0); x1=min(x1+3,W); tr=im[2,x0:x1]; al=np.ones((1,x1-x0,1),np.float32); al[:,:3,0]=al[:,-3:,0]=.5
        for j in range(1,dy+1):
            dx=int(round(sl*j)); u=max(x0+dx,0); v=min(x1+dx,W)
            if v>u: q=slice(u-x0-dx,v-x0-dx); ext[dy-j,u:v]=(ext[dy-j,u:v]*(1-al[0,q])+tr[q]*al[0,q]).astype(np.uint8)
    return ext
def arriba(im,dy,e=1):
    dy=int(round(dy)); return im if dy<=0 else np.vstack([tira(im,e,dy),im[:H-dy]])
def lupa(im,z,cx=.5,cy=.5):
    if z<=1.0005: return im
    M=np.array([[z,0,W*cx*(1-z)],[0,z,H*cy*(1-z)]],np.float32); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def limpia_techo(im):
    """quita las motitas oscuras del techo del microondas"""
    z=im[:430]; g=cv2.cvtColor(z,cv2.COLOR_BGR2GRAY); k=(cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))>26).astype(np.uint8)
    n,l,st,ce=cv2.connectedComponentsWithStats(k); q=np.zeros_like(k); b=[i for i in range(1,n) if st[i,4]>=5]
    for i in b:
        if st[i,2]<42 and st[i,3]<36 and st[i,1]>8 and sum(np.hypot(*(ce[i]-ce[j]))<60 for j in b)<=5: q[l==i]=1
    if not q.any(): return im
    im=im.copy(); im[:430]=cv2.inpaint(z,cv2.dilate(q,np.ones((9,9),np.uint8)),7,cv2.INPAINT_TELEA); return im
def zmicro(s): return 1+.10*(1-suave(min(max((s-3.1)/1.1,0),1)))      # esconde la etiqueta con codigo del microondas
class Clip:
    def __init__(s,n): s.d=f'{R}real/{n}/'; s.u=max(int(x[:5]) for x in os.listdir(s.d)); s.m=functools.lru_cache(12)(lambda k: cv2.imread(f'{s.d}{k:05d}.jpg'))
    def en(s,t): return s.m(min(int(round(t*60)),s.u))
prom=lambda L: L[0] if len(L)==1 else np.clip(np.mean([x.astype(np.float32) for x in L],0)+.5,0,255).astype(np.uint8)
def barrido(fn,a,b,paso,maxn=9):
    n=int(min(maxn,max(1,round(abs(b-a)/paso)))); return prom([fn(a+(b-a)*(i+.5)/n) for i in range(n)])
# tramos con camara real: (ini, fin, clip, seg0, velocidad)
REAL=[(12.30,14.80,'Video_267440',1.82,1.0),(14.80,16.20,'Video_267440',4.32,1.65),(16.20,20.40,'DJI_143948',4.66,1.0),
 (25.75,27.55,'DJI_143948',8.9,.95)]
S6=Pch([20.4,21.6,23.36,23.46,23.62,23.8,25.75],[0,11,26,29,42,48,84])
S5=Pch([27.55,29.75],[70,119]); S2=Pch([31.10,31.40,31.72,31.95],[22,31,41,52])
clips={}
def final(k):   # DJI_143928 desde el cuadro 506: se queda pensando a media velocidad y luego se va
    return cv2.imread(f'{R}f120/8_fin/{k:04d}.jpg') if k<=84 else cv2.imread(f'{R}real/DJI_143928/{min(548+k-84,577):05d}.jpg')
def cuadro(n):
    t=n/FPS; d=.5/FPS
    if n>=1917: return final(n-1917)
    if t<CONG[0]-1e-6:
        a,b=float(pos(t)),float(pos(min(t+d,CONG[0]))); return arriba(barrido(continua,a,b,.34),DYt(t),min(int(a//119)+1,5))
    if t<CONG[1]-1e-6: return continua(P(5,88))
    if t<REB3D[1]-1e-6:
        g=lambda x: P(5,88)*(1-suave(min(max((x-REB3D[0])/(REB3D[1]-REB3D[0]),0),1))); return barrido(continua,g(t),g(t+1/FPS),2.0)
    if t<REBR[1]-1e-6:
        c=clips.setdefault('r',Clip('Video_267440')); g=lambda x:12.50-(12.50-1.82)*((min(x,REBR[1])-REBR[0])/(REBR[1]-REBR[0]))**1.15
        return lupa(barrido(c.en,g(t)+.3*(g(t+1/FPS)-g(t)),g(t),1/60,8),zmicro(g(t)),.5,1)
    for a,b,c,s,v in REAL:
        if a-1e-6<=t<b-1e-6:
            q=s+(t-a)*v; im=clips.setdefault(c+str(a),Clip(c)).en(q); return lupa(limpia_techo(im) if q<4.7 else im,zmicro(q),.5,1) if c=='Video_267440' else im
    if 29.75-1e-6<=t<31.10-1e-6: return serio((t-29.75)/1.35)
    if 20.4-1e-6<=t<25.75-1e-6:
        z=1+.13*suave(min((t-20.4)/2.96,1)) if t<23.36 else 1.13-.13*suave(min((t-23.36)/.22,1))
        return lupa(barrido(lambda f:escena(6,f),float(S6(t)),float(S6(t+d)),.34),z,.5,.42)
    if 27.55-1e-6<=t<29.75-1e-6: return escena(5,float(S5(t)))
    return barrido(lambda f:escena(2,f),float(S2(t)),float(S2(min(t+d,31.95))),.34)
def serio(x):   # DJI_143928, 0 a 0,70 s, boca cerrada, a media velocidad (cuadros a 120)
    return cv2.imread(f'{R}f120/7_serio/{int(round(x*82)):04d}.jpg')
FIN=2030
if __name__=='__main__':
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,FIN)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','12','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[1]],stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(cuadro(n).tobytes())
    p.stdin.close(); p.wait()
