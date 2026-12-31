"""Voz original, sin síntesis, puertas de ruido ni sustitución de palabras."""
from base import *
def color(x):
    # Promedio por octavas parciales sobre la porción hablada.
    f,t,z=S.stft(x,F,nperseg=2048,noverlap=1536)
    p=np.abs(z)**2
    e=np.sum(p,axis=0)
    p=np.mean(p[:,e>np.percentile(e,48)],axis=1)
    return np.array([10*np.log10(p[(f>k*.72)&(f<k*1.38)].mean()+1e-12) for k in bands])
bands=np.array([115,170,240,340,470,670,940,1350,1900,2700,3800,5300,7500,10500])
meter=pyln.Meter(F)
def eq(x,g):
    h=S.firwin2(513,np.r_[0,bands,24000],db(np.r_[g[0],g,0]),fs=F)
    return S.oaconvolve(x,h,mode='same')
def nivel(x,L):
    # Compresión de picos moderada con detección suavizada, sin levantar pausas.
    y=x*db(-21-meter.integrated_loudness(x))
    env=np.sqrt(np.maximum(smooth(y*y,n(.035)),1e-14))
    y*=db(-.42*smooth(np.maximum(level(env)+17,0),n(.065)))
    return y*db(L-meter.integrated_loudness(y))
def hacer():
    A,B,C=[filt(read(P/'voz'/(k+'.wav')),72,'highpass') for k in 'ABC']
    r=filt(read(clip('DJI_143948'),4.6,8.86),87,'highpass')
    gr=filt(read(clip('DJI_143928'),8.17,9.62),100,'highpass')
    gr[:n(.118)]=filt(gr[:n(.118)],610,'highpass')
    delta=color(r[n(.06):n(4.22)])-color(np.r_[A,B,C])
    delta-=np.mean(delta[2:-2])
    delta=np.clip(smooth(delta,3)*.58,-3.8,3.8)
    print('Corrección en dB',np.round(delta,1))
    # Los márgenes protegen fonemas que continúan más allá de palabras.json.
    v=np.zeros(N)
    for src,partes in [(A,[(.25,len(A)/F,-.25)]),
        (B,[(.20,2.70,12.10),(4.883,6.16,10.016),(6.20,9.965,14.20),(10.06,13.62,14.05)]),
        (C,[(.20,2.36,27.35),(2.565,3.92,27.25),(4.15,4.95,27.)])]:
        x=nivel(eq(src,delta),-21)
        for a,b,off in partes:
            y=fade(x[n(a):n(b)],.005,.017)
            paste(v,y,a+off)
    r[:n(.108)]=0
    r[n(.108):]=fade(r[n(.108):],.026,.034)
    paste(v,nivel(eq(r,-delta*.29),-21.2),16.14)
    paste(v,fade(nivel(gr,-23.4),.009,.038),31.95)
    return stereo(v)
if __name__=='__main__':
    v=hacer()
    save(D/'voz.wav',v)
    preview('voz1',v)
    for s,edges in [('B',[(9.7,10.26),(13.47,13.79)]),('C',[(3.67,4.15)])]:
        x=read(P/'voz'/(s+'.wav'))
        for a,b in edges: print(s,a,'20ms',*[round(level(rms(x[i:i+960]))) for i in range(n(a),n(b),960)])
    x=read(P/'material/musica/Spicy.mp4',mono=False)
    sf.write(W/'spicy.wav',x,F,'FLOAT')
    preview('spicy',x)
    for band in [[45,150],[1500,7200]]:
        y=filt(x.mean(1),band)
        e=np.mean(y[:len(y)//480*480].reshape(-1,480)**2,axis=1)
        p=S.find_peaks(e,distance=28,prominence=e.max()*.065)[0]
        print(band,[(i/100,round(level(np.sqrt(e[i])))) for i in p[:85]])
