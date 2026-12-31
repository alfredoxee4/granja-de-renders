"""Utilidades de audio. Ejecutar desde cualquier ruta. No se procesa imagen del proyecto."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np, scipy.signal as S, soundfile as sf, subprocess as sp
from scipy.ndimage import uniform_filter1d as smooth, maximum_filter1d as maximum
from pathlib import Path
import pyloudnorm as pyln
P=Path(__file__).resolve().parents[2]
W=P/'trabajo/sonido'
# Se evalúa la candidata antes de sustituir la entrega que ya usa montaje.
D=W/'dic31'
E=D/'efectos'
for d in [W,D,E]: d.mkdir(parents=True,exist_ok=True)
F=48000
n=lambda s: int(round(s*F))
N=1624000  # 2030 cuadros, 800 muestras por cuadro
db=lambda g: 10**(g/20)
level=lambda v: 20*np.log10(np.maximum(1e-10,v))
rms=lambda x: np.sqrt(np.mean(x*x))
peak=lambda x: np.max(np.abs(x))
norm=lambda x: x/max(1e-9,peak(x))
def filt(x,bands,kind='bandpass',order=2):
    return S.sosfilt(S.butter(order,bands,btype=kind,fs=F,output='sos'),x,axis=0)
def fade(x,a=.004,b=.012):
    y=x.copy()
    for arr,dur in [(y,a),(y[::-1],b)]:
        k=min(n(dur),len(y))
        if k: arr[:k]*=(np.sin(np.linspace(0,np.pi/2,k))**2).reshape((-1,)+(1,)*(y.ndim-1))
    return y
def stereo(x): return np.stack([x,x],axis=1) if x.ndim==1 else x
def paste(dest,x,t):
    i=n(t); z=max(0,-i); j=min(len(x),len(dest)-i)
    if j>z: dest[i+z:i+j]+=x[z:j]
def read(file,a=0,b=None,mono=True):
    if str(file).endswith('.wav'):
        x,s=sf.read(file,start=n(a),stop=None if b is None else n(b),always_2d=True)
        assert s==F
    else:
        cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(file),'-ss',str(a)]
        if b is not None: cmd+=['-t',str(b-a)]
        raw=sp.check_output(cmd+['-vn','-ar',str(F),'-ac','2','-f','f32le','pipe:1'])
        x=np.frombuffer(raw,np.float32).reshape((-1,2)).astype(float)
    return x.mean(axis=1) if mono else stereo(x[:,0]) if x.shape[1]==1 else x
def clip(s): return P/'material/clips'/(s+'.mp4')
def save(p,x):
    assert peak(x)<1 and np.isfinite(x).all(), (p,peak(x))
    t=W/('listo_'+p.name)
    sf.write(t,x,F,'PCM_24')
    os.replace(t,p)
def preview(name,x):
    p=W/(name+'.mp4')
    y=stereo(x).astype('<f4')
    sp.run(['ffmpeg','-loglevel','error','-y','-filter_threads','1','-f','f32le','-ar',str(F),'-ac','2','-i','pipe:0','-f','lavfi','-i','color=c=black:s=160x160:r=5:d='+str(len(x)/F),'-map','1:v','-map','0:a','-c:v','libx264','-threads','1','-preset','ultrafast','-c:a','aac','-b:a','256k','-t',str(len(x)/F),str(p)],input=y.tobytes(),check=True)
    print(p.name,len(x)/F)
