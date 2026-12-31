"""Verificar la candidata. Con --guardar, copiar los WAV locales ya escuchados a entrega/."""
from base import *
from mezcla import medidor,diferencia
import sys,json,shutil

salida=P/'entrega/sonido'
def validar(d):
    datos=(P/'entrega/codigo' if d==salida else d)/'niveles.json'
    info=json.loads(datos.read_text())
    def abrir(p,dur=N/F):
        q=sf.info(p)
        assert (q.samplerate,q.channels,q.subtype,q.frames)==(F,2,'PCM_24',n(dur)),(q,p)
        return read(p,mono=False)
    x=abrir(d/'mezcla.wav')
    v=abrir(d/'voz.wav')
    m=abrir(d/'musica.wav')
    assert peak(m[n(9.65):n(12.35)])==0 and peak(m[n(31.95):])==0
    assert peak(v[n(9.65):n(11.05)])==0
    assert not v[n(31.95):].any() and peak(x[n(31.95):])<db(-17)
    assert not x[0].any() and not x[-1].any()
    y=v+m
    assert len(info['efectos'])==len(list((d/'efectos').glob('*.wav')))==42
    for nom,t,dur,pk in info['efectos']:
        w=abrir(d/'efectos'/(nom+'.wav'),dur)
        assert abs(level(peak(w))-pk)<.011,nom
        paste(y,w,t)
    dif=level(peak(y-x))
    print('Error de suma en dBFS',round(dif,2))
    assert dif < -115
    del y
    for a,b in [(9.65,10.10),(10.10,10.55),(10.55,11.05)]:
        p=level(peak(x[n(a):n(a+.28)]))
        assert abs(p+14.7268)<.002 and peak(x[n(a+.28):n(b)])==0
        print('Bip',a,round(float(p),4),round(float(p+21.7268),3))
    I,tp,ran=medidor(x)
    print('LUFS, dBTP, LRA, pico de muestra',I,tp,ran,round(level(peak(x)),3))
    assert abs(I+14)<.06 and -1.08<=tp<=-1
    delta=diferencia(v,m)
    print('Diferencia voz y música por tramo',delta)
    assert all(8<=e<=9 for e in delta)
    print('Control correcto',d)
    return info

def guardar():
    info=validar(D)
    def copia(origen,destino):
        temporal=W/('publicar_'+destino.name)
        shutil.copyfile(origen,temporal)
        os.replace(temporal,destino)
    for nombre,t,dur,pk in info['efectos']:
        rel=Path('efectos')/(nombre+'.wav')
        copia(D/rel,salida/rel)
    for nombre in ('voz.wav','musica.wav'):
        copia(D/nombre,salida/nombre)
    copia(D/'niveles.json',P/'entrega/codigo/niveles.json')
    copia(D/'mezcla.wav',salida/'mezcla.wav')
    validar(salida)
if __name__=='__main__':
    if '--guardar' in sys.argv: guardar()
    elif '--entrega' in sys.argv: validar(salida)
    else: validar(D)
