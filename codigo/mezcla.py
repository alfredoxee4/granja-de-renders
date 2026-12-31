"""Mezcla sin bombeo. Los WAV de voz, música y efectos están impresos al nivel final."""
from base import *
import json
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
        # Abrir espacio a las consonantes cuando entran los metales.
        if i==0:
            # Dejar sitio al primer "Le" y al final de "dedo".
            t=np.arange(len(y))/F
            y*=db(np.interp(t,[0,.09,.37,8.65,9.245,9.65],[-.8,-2,0,0,-2.1,-2.1]))[:,None]
        else:
            t=i+np.arange(len(y))/F
            medios=S.sosfiltfilt(S.butter(2,[795,3660],'bandpass',fs=F,output='sos'),y,axis=0)
            w=np.interp(t,[20.00,21.64,23.55,24.55,27.62,29.2,31.95],
                          [0,.21,.36,.24,.31,.2,.18])
            y-=medios*w[:,None]
            y*=db(np.interp(t,[12.35,18.92,20.6,21.85,22.68,23.7,24.6,26.3,27.55,29.55,31.95],
                                [0,0,-1,-3.4,-4.6,-4.45,-3.6,-3.6,-4.0,-3.25,-3.6]))[:,None]
            del medios
            y*=db(np.interp(t,[23.42,23.93,24.14,24.54,24.92,25.45,25.68,26.14],
                              [0,-2.45,-2.45,0,0,-2.3,-2.3,0]))[:,None]
            # Justo antes del corte entra un acento de piano de 90 ms.
            # Dejar libre la r de "amasar" sin adelantar el silencio.
            y*=db(np.interp(t,[31.75,31.81,31.857,31.95],[0,-2,-8,-8]))[:,None]
        paste(m,fade(y,.001,.004),i)
    for (i,j,_),d in zip(cortes,diferencia(v,m)):
        m[n(i):n(j)]*=db(d-8.72)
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
    for iteration in range(5):
        red=np.maximum(level(env)+g-ceiling,0.)
        red=np.maximum(smooth(red,n(.006)),smooth(maximum(red,n(.048)),n(.047))*.76)
        mult=db(g-red)[:,None]
        # Las tres señales están ya a nivel final, +7,00 dB con respecto a v1.
        # En este intervalo no hay voz, música ni otro efecto.
        mult[n(9.65):n(11.05)]=1
        z=x*mult
        if iteration==0:
            g+=-14-meter.integrated_loudness(z)
            continue
        l,tp,lra=medidor(z)
        print('EBU',l,tp,lra,'máx. reducción',round(np.max(red),2))
        if abs(l+14)<.015 and -1.04<=tp<=-1.00: break
        g+=-14-l
        ceiling+=-1.015-tp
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
    assert len(z)==N==1624000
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
    print('Candidata',D/'mezcla.wav')
    print('Voz menos música',diferencia(v,m))
    stats={'cortes':cortes,'diferencia':diferencia(v,m),'efectos':lista,'EBU':medidor(read(D/'mezcla.wav',mono=False))}
    (D/'niveles.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
    print('Final',stats['EBU'])
    preview('mezcla'+version,z)
if __name__=='__main__':
    import sys
    hacer(sys.argv[1] if len(sys.argv)>1 else '31')
