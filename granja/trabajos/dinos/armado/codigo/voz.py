import wave,numpy as np,sys; sys.path.insert(0,'/root/w/mont'); from plan import *
sr=48000; from math import gcd
import subprocess
o=np.zeros(int(sum(k for *_,k in TOMAS)/60*sr)+sr,np.float32)
def lee(a): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'/root/w/voz/crudas/{a}.wav','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
# la voz de HeyGen se empareja con la grabación real: mismo color (curva suave, máximo 6 dB) y mismo volumen
def esp(x):
    n=4096;w=np.hanning(n);X=np.array([np.abs(np.fft.rfft(x[i:i+n]*w))**2 for i in range(0,len(x)-n,n//2)]);e=X.sum(1);return X[e>np.quantile(e,.45)].mean(0)
fr=np.fft.rfftfreq(4096,1/sr);sua=lambda P:np.array([P[(fr>=f/1.19)&(fr<=f*1.19+12)].mean() for f in fr])
G=np.concatenate([lee(f'{i:02d}') for i in (1,2,3,4,5,6,8,9)]);R=lee('A')
C=5*np.log10(sua(esp(R))/sua(esp(G)))*2;b=(fr>250)&(fr<5000);C-=np.median(C[b]);C=np.clip(C,-6,6);C[fr<70]=C[np.searchsorted(fr,70)];C[fr>13000]=np.minimum(C[fr>13000],0)
print('ajuste dB',{f:round(float(C[np.searchsorted(fr,f)]),1) for f in (100,160,250,500,1000,2000,3500,6000,9000,12000)})
from scipy.signal import firwin2,fftconvolve
F_=firwin2(2047,fr/(sr/2),10**(C/20))
def niv(x): e=np.array([(x[i:i+2400]**2).mean() for i in range(0,len(x)-2400,1200)]);return 10*np.log10(e[e>e.max()*.02].mean())
gan=10**((niv(R)-niv(fftconvolve(G,F_,'same')))/20)
print('nivel',round(niv(R),1),round(niv(G),1))
def f0(x):
    o=[]
    for i in range(0,len(x)-2400,1200):
        y=x[i:i+2400];y=y-y.mean()
        if (y**2).mean()<1e-3: continue
        c=np.correlate(y,y,'full')[2399:];k=np.argmax(c[160:600])+160
        if c[k]>.5*c[0]:o.append(sr/k)
    return round(float(np.median(o)),1),np.round(np.quantile(o,[.1,.9]),0)
print('tono real',f0(R),'heygen',f0(G))
def lee2(a): x=lee(a); return x if a=='A' else fftconvolve(x,F_,'same').astype('f')*gan
for a,x,y,h in VOZ:
    s=lee2(a)[int(x*sr):int(y*sr)].copy(); f=int(.01*sr); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); i=int(h*sr); o[i:i+len(s)]+=s
o.tofile('/root/w/mont/voz.f32'); print(len(o)/sr)
