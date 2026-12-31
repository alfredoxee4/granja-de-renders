# arma.py : une tomas reales, 3D, título y subtítulos. uso: python arma.py SALIDA.mp4 [ancho] [crf] [desde] [hasta]
import sys,os,subprocess,numpy as np,cv2; sys.path.insert(0,'/root/w/mont'); from plan import *
OUT=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 1080; CRF=sys.argv[3] if len(sys.argv)>3 else '12'; H=W*16//9
TOT=sum(k for *_,k in TOMAS); D0=int(sys.argv[4]) if len(sys.argv)>4 else 0; D1=int(sys.argv[5]) if len(sys.argv)>5 else TOT
G='/home/claude/granja-de-renders/granja/trabajos/dinos/'
def tubo(src,a,k,vf=''):
    p=subprocess.Popen(['ffmpeg','-v','error']+src+['-vf',f"select='between(n,{a},{a+k-1})',{vf}scale={W}:{H}:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709,format=bgr24",'-fps_mode','passthrough','-frames:v',str(k),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    n=0;u=None
    while n<k:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        u=np.frombuffer(b,np.uint8).reshape(H,W,3); n+=1; yield u
    p.kill()
    while n<k: n+=1; yield u if u is not None else np.full((H,W,3),40,np.uint8)
def clip(f,a,k):
    s=max(0,a/ (60000/1001 if 'dic25' in f else 60)-.5); r=round(s*(60000/1001 if 'dic25' in f else 60)); s=(r-.5)/(60000/1001 if 'dic25' in f else 60) if r>0 else 0
    return tubo((['-ss',f'{s:.5f}'] if r>0 else [])+['-i',f],a-r,k)
def seq(d,a,k,ext): return tubo(['-framerate','60','-start_number',str(a),'-i',f'{d}/%05d.{ext}'],0,k)
def fuente(n,f,a,k):
    if f in T: return clip(T[f],a,k)
    if f=='A': return clip(T['i0216'],384+a-1,k) if os.environ.get('A_ORIG') else seq('/root/w/A',a,k,'jpg')
    e=f.lower()
    if os.path.isdir(f'/root/w/cg/{e}') and len(os.listdir(f'/root/w/cg/{e}'))>=k: return tubo(['-framerate','60','-start_number','1','-i',f'/root/w/cg/{e}/%04d.png'],a-1,k)
    if os.environ.get('BAJA') and os.path.isdir(f'/root/w/bajaok/{e}'): return tubo(['-framerate','60','-start_number','1','-i',f'/root/w/bajaok/{e}/%04d.png'],a-1,k)
    m=G+f'muestras/{e}.mp4'
    if os.path.exists(m): return tubo(['-i',m],a-1,k,'fps=60,' )
    R={'E1':('/root/w/H',78),'E5':('/root/w/A',96),'E7':('/root/w/A',545)}
    if f in R: return seq(R[f][0],R[f][1]+a-1,k,'jpg')
    def g():
        im=np.full((H,W,3),60,np.uint8); cv2.putText(im,f,(W//3,H//2),0,W/250,(255,255,255),3)
        for _ in range(k): yield im
    return g()
LUZ={'e2':1.12,'e3':1.06,'e4':1.05,'e8':1.20}      # las escenas de noche, un poco más claras para el teléfono
def tono(im,g,c=.10):
    x=np.arange(256)/255; y=x**(1/g); y=y+c*(y-.5)*4*y*(1-y); return cv2.LUT(im,(y.clip(0,1)*255+.5).astype(np.uint8))
def capa(p):
    q=cv2.imread(p,-1); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA) if W!=1080 else q
    a=q[...,3:].astype(np.float32)/255; y=np.where(a.max((1,2))>0)[0]; x=np.where(a.max((0,2))>0)[0]; s=np.s_[y[0]:y[-1]+1,x[0]:x[-1]+1]; return s,a[s],q[...,:3][s]*a[s]
def pon(im,c,o):
    if o<=0: return
    s,a,q=c; im[s]=(im[s]*(1-a*o)+q*o+.5).astype(np.uint8)
def sua(x): x=min(1,max(0,x)); return x*x*(3-2*x)
TI=capa('/root/w/mont/titulo.png'); SU=[(a,b,capa(f'/root/w/mont/sub_{i:02d}.png')) for i,(a,b,_,_) in enumerate(SUBS)]
MA=capa('/root/w/mont/marca.png'); MARCA=(404,612)       # etiqueta de la marca, mientras Archie la descubre
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-profile:v','high','-level','4.2','-preset','slow' if W==1080 else 'veryfast','-crf',CRF,'-maxrate','60M','-bufsize','60M','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
t=0
for n,f,a,k in TOMAS:
    if t+k<=D0 or t>=D1: t+=k; continue
    for i,q in enumerate(fuente(n,f,a,k)):
        g=t+i
        if g<D0 or g>=D1: continue
        im=q.copy()
        if n in LUZ: im=tono(im,LUZ[n])
        if n=='agarra': im=np.array(reen7(im,97+i))
        if g<TIT: pon(im,TI,1-sua((g-(TIT-1))/6))
        if MARCA[0]<=g<MARCA[1] and '0'==os.environ.get('LIMPIO','0'): pon(im,MA,min(sua((g-MARCA[0]+1)/8),sua((MARCA[1]-g)/8)))
        for x,y,c in SU:
            if x<=g<y: pon(im,c,min(sua((g-x+1)/4),1))
        enc.stdin.write(im.tobytes())
    t+=k
enc.stdin.close(); enc.wait(); print(OUT,t)
