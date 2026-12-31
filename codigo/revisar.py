"""Crea escuchas de control a pantalla negra, exclusivamente dentro de trabajo/sonido."""
from base import *
import sys,json,math
datos=json.loads((Path(__file__).with_name('niveles.json')).read_text())
def pruebas(version):
    x=read(D/'mezcla.wav',mono=False)
    y=read(D/'voz.wav',mono=False)+read(D/'musica.wav',mono=False)
    solos=[]
    i=0
    for nombre,inicio,dur,pico in datos['efectos']:
        a=read(E/(nombre+'.wav'),mono=False)
        assert len(a)==n(dur)
        paste(y,a,inicio)
        # El ajuste de volumen sólo sirve para examinar el timbre por separado.
        l=math.ceil(dur+.26)
        solo=np.zeros((n(l),2))
        paste(solo,norm(a)*.68,.08)
        solos.append(solo)
        print(i,i+l,nombre)
        i+=l
    print('Error máximo de la suma de pistas dBFS',level(peak(y-x)))
    preview('solos'+version,np.concatenate(solos))
    mono=filt(x.mean(axis=1),[350,7000],order=4)
    preview('movil'+version,norm(mono)*.82)
    preview('bucle'+version,np.concatenate([x[-n(2.52):],x[:n(2.32)]]))
if __name__=='__main__': pruebas(sys.argv[1])
