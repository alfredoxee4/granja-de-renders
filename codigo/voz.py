"""Voz original, cortes de Alfredo sin síntesis ni puertas de ruido."""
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
def perspectiva(x):
    # Reflexiones muy tempranas y débiles. No se abre o cierra ninguna puerta.
    voz=x.copy()
    pared=filt(x,[210,5900])
    for retardo,ganancia in [(.0073,.038),(.0117,-.027),(.021,.029),(.0274,.015)]:
        paste(voz,pared*ganancia,retardo)
    return voz
def unir_fase(izq,der,d):
    # Alinear los periodos graves dentro de la vocal o la nasal.
    # La transición suma uno y sólo usa muestras de las dos tomas.
    k=n(d)
    h=der[:k+n(.008)]
    c=S.correlate(h,izq[-k:],mode='valid')/np.sqrt(S.correlate(h*h,np.ones(k),mode='valid')+1e-12)
    der=der[c.argmax():]
    w=np.sin(np.linspace(0,np.pi/2,k))**2
    return np.r_[izq[:-k],izq[-k:]*(1-w)+der[:k]*w,der[k:]]

def mismo(A):
    # De A se conservan el "yo", el ataque de "mis" y la entrada de la segunda m.
    # Se prolonga la i unos 30 ms con ciclos contiguos de esa misma vocal.
    a=n(7.46)
    x=unir_fase(A[a:n(7.982)],A[n(7.936):n(8.042)],.012)
    x*=db(np.interp(np.arange(len(x))/F,
        [.425,.477,.492,.527,.546,.576,.61],[0,0,1,1.6,1,-1,0]))
    # Se toman 112 ms de "yo mismo" sin la s de la palabra siguiente.
    # El original permanece en material. Sólo se lee la porción que se va a usar.
    nota=next(p for p in sorted((P/'material/voz_notas').glob('*.m4a')) if p.stat().st_size>1000000)
    mo=filt(read(nota,78.575,78.687),72,'highpass')
    assert len(mo)==n(.112) and abs(level(rms(mo))+24.7)<1.0
    # Cambio progresivo de velocidad para acercar la altura de la vocal
    # al descenso de tono que ya se oye al final de la frase en A.
    k=round(2*len(mo)/(.803+.720))
    pos=np.cumsum(np.linspace(.803,.720,k))-.803
    y=np.interp(pos,np.arange(len(mo)),mo)
    y*=db(np.interp(np.arange(len(y))/F,[0,.02,.036,.065,.088,.108,.124,.135,.16],
                    [5,5,5.8,8,6.4,3.8,1.8,-1,-8]))
    y=eq(y,np.array([0,-1,0,0,3.9,4.7,5,4,3.8,4,1.5,.6,0,-2]))
    z=unir_fase(x,fade(y,0,.034),.025)
    # Caída de aire de la vocal de A sin la explosión de la t.
    aire=A[n(8.195):n(8.296)].copy()
    aire*=db(np.interp(np.arange(len(aire))/F,
                [0,.014,.025,.035,.05,.06,.104],[9,12,10,7,2,4,3]))
    w=np.sin(np.linspace(0,np.pi/2,n(.063)))**2
    z=np.r_[z[:-len(w)],z[-len(w):]*(1-w*.65)+aire[:len(w)]*w,aire[len(w):]]
    final=A.copy()
    final[a:n(8.296)]=0
    final[a:a+len(z)]=fade(z,0,.009)
    return final

def hacer():
    A,B,C=[filt(read(P/'voz'/(k+'.wav')),72,'highpass') for k in 'ABC']
    r=filt(read(clip('DJI_143948'),4.6,8.86),87,'highpass')
    delta=color(r[n(.06):n(4.22)])-color(np.r_[A,B,C])
    delta-=np.mean(delta[2:-2])
    delta=np.clip(smooth(delta,3)*.58,-3.8,3.8)
    print('Corrección en dB',np.round(delta,1))
    # Los márgenes protegen fonemas que continúan más allá de palabras.json.
    v=np.zeros(N)
    for src,partes in [(mismo(A),[(.25,len(A)/F,-.25)]),
        # Solo se acorta el hueco de B tras el segundo "pollo". Esos 170 ms
        # pasan al final de "proteína" para mantener "Y ella" en su sitio.
        (B,[(.20,2.70,12.10),(4.883,6.16,10.016),(6.20,9.965,14.20),
            (10.06,11.765,14.05),(11.935,13.655,13.88)]),
        (C,[(.20,2.36,27.35),(2.565,4.016,27.25),(4.15,4.95,27.)])]:
        x=nivel(perspectiva(eq(src,delta)),-21)
        for a,b,off in partes:
            y=fade(x[n(a):n(b)],.005,.017)
            paste(v,y,a+off)
    # Apoyo de palabras débiles, no de pausas ni de respiraciones.
    puntos=[(0,1.1),(.33,.5),(.58,0),(8.30,0),(8.95,.7),(9.17,1.8),(9.5,1.8),(9.65,0),
            (21.75,0),(22.36,2.1),(23.36,2.1),(23.65,1.65),(24.1,0),(25.08,1.15),(25.72,0),
            (26.78,0),(27.35,1.5),(27.51,1.5),(27.59,-.6),(28.04,0),(31.44,0),(31.672,1.3),(31.718,3.6),(31.75,3.6),(31.776,1.3),(31.80,1.5),(31.838,3.1),(31.884,3.1),(31.95,0)]
    v*=db(np.interp(np.arange(N)/F,*zip(*puntos)))
    # Dar aire a las vocales de cierre que caen bajo los acentos de Spicy.
    for a,b,c,d,g in [(9.205,9.314,9.360,9.422,4.25),
                      (23.912,23.978,24.04,24.111,5.1),
                      (25.490,25.578,25.63,25.72,3.75)]:
        i,j=n(a),n(d)
        v[i:j]*=db(np.interp(np.arange(i,j)/F,[a,b,c,d],[0,g,g,0]))
    r[:n(.122)]=0
    r[n(.122):]=fade(r[n(.122):],.019,.042)
    # Atenuar sólo los parciales del sonido de fondo de 7,97 a 8,29 s del DJI.
    fondo=r.copy()
    for centro in (345,688,1038,1377,1722):
        b,a=S.iirnotch(centro,centro/42,fs=F)
        fondo=S.filtfilt(b,a,fondo)
    w=np.interp(np.arange(len(r))/F+4.6,[7.78,7.98,8.29,8.47],[0,.55,.55,0])
    r+=(fondo-r)*w
    paste(v,nivel(eq(r,-delta*.43),-21.25),16.14)
    assert not v[n(31.95):].any()
    return stereo(v)
if __name__=='__main__': preview('voz31',hacer())
