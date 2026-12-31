"""Mezcla sin bombeo. Los WAV de voz, música y efectos están impresos al nivel final."""
from base import *
import json
from scipy.ndimage import maximum_filter1d
import voz,efectos
cortes=[(0.,9.65,2.393),(12.35,31.95,11.890)]
def banda(x):
    return filt(x,[350,7000],'bandpass',4)
def diferencia(v,m):
    a,b=banda(v),banda(m)
    return [float(level(rms(a[n(i):n(j)])/rms(b[n(i):n(j)]))) for i,j,_ in cortes]
def cancion(v):
    p=W/'spicy.wav'
    if not p.exists(): sf.write(p,read(P/'material/musica/Spicy.mp4',mono=False),F,'FLOAT')
    m=np.zeros_like(v)
    for i,j,s in cortes:
        y=read(p,s,s+j-i,False)
        y=filt(y,40,'highpass')
        y-=.44*S.sosfiltfilt(S.butter(2,255,fs=F,output='sos'),y,axis=0)
        # Dos texturas musicales. Transición larga hasta los metales, sin puerta de voz.
        if i>0:
            t=np.arange(len(y))/F
            y*=db(np.interp(t,[0,6.8,8.6,9.52,11.2,13,19.6],[0,0,-1.2,-2.7,-3.5,-3.2,-3.2]))[:,None]
        paste(m,fade(y,.001,.004),i)
    for (i,j,_),d in zip(cortes,diferencia(v,m)):
        m[n(i):n(j)]*=db(d-8.55)
    return m
def medidor(x):
    sf.write(W/'medir.wav',x,F,'FLOAT')
    r=sp.run(['ffmpeg','-hide_banner','-nostdin','-threads','1','-filter_threads','1','-i',str(W/'medir.wav'),'-af','loudnorm=I=-14:TP=-1:LRA=10:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
    q=json.loads(r[r.rindex('{'):r.rindex('}')+1])
    return tuple(float(q[k]) for k in ('input_i','input_tp','input_lra'))
def limitar(x):
    # Detección enlazada L/R con anticipo y liberación continua. Nunca normalizar por palabra.
    p=np.max(abs(x),axis=1)
    env=maximum(p,n(.012)+1)
    meter=pyln.Meter(F)
    g=-14-meter.integrated_loudness(x)
    ceiling=-1.17
    for iteration in range(4):
        red=np.maximum(level(env)+g-ceiling,0.)
        red=np.maximum(smooth(red,n(.006)),smooth(maximum(red,n(.048)),n(.047))*.76)
        mult=db(g-red)[:,None]
        z=x*mult
        if iteration==0:
            g+=-14-meter.integrated_loudness(z)
            continue
        l,tp,lra=medidor(z)
        print('EBU',l,tp,lra,'máx. reducción',round(np.max(red),2))
        if abs(l+14)<.035 and -1.06<=tp<=-1.00: break
        g+=-14-l
        ceiling+=-1.024-tp
    assert peak(z)<1
    return mult
def hacer(version):
    v=voz.hacer()
    m=cancion(v)
    items=efectos.crear()
    f=np.zeros_like(m)
    for nombre,t,x in items: paste(f,x,t)
    mult=limitar(v+m+f)
    z=(v+m+f)*mult
    assert len(z)==1603200
    v*=mult
    m*=mult
    save(D/'voz.wav',v)
    save(D/'musica.wav',m)
    lista=[]
    for nombre,t,x in items:
        a=n(t)
        x=x*mult[a:a+len(x)]
        save(E/(nombre+'.wav'),x)
        lista.append([nombre,t,round(len(x)/F,6),round(float(level(peak(x))),2)])
    save(D/'mezcla.wav',z)
    print('Publicada',D/'mezcla.wav')
    print('Voz menos música',diferencia(v,m))
    stats={'cortes':cortes,'diferencia':diferencia(v,m),'efectos':lista,'EBU':medidor(read(D/'mezcla.wav',mono=False))}
    (Path(__file__).with_name('niveles.json')).write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
    print('Final',stats['EBU'])
    preview('mezcla'+version,z)
if __name__=='__main__':
    import sys
    hacer(sys.argv[1] if len(sys.argv)>1 else '1')
