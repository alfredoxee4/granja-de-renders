"""Crea escuchas de control a pantalla negra, exclusivamente dentro de trabajo/sonido."""
from base import *
import sys,json,math
def aislados(version,lista):
    solos=[]
    i=0
    for nombre,a in lista:
        # El ajuste de volumen sólo sirve para examinar el timbre por separado.
        l=math.ceil(len(a)/F+.26)
        solo=np.zeros((n(l),2))
        paste(solo,norm(a)*.68,.08)
        solos.append(solo)
        print(i,i+l,nombre)
        i+=l
    preview('solos'+version,np.concatenate(solos))
def pruebas(version):
    datos=json.loads((D/'niveles.json').read_text())
    x=read(D/'mezcla.wav',mono=False)
    v=read(D/'voz.wav')
    y=stereo(v)+read(D/'musica.wav',mono=False)
    palabra=np.r_[fade(v[n(7.57):n(8.10)],.002,.02),np.zeros(n(.25))]
    frase=fade(v[n(5.875):n(9.60)],.007,.01)
    telefono=norm(filt(frase,[350,7000],order=4))*.82
    preview('mismo'+version,np.r_[np.tile(palabra,4),frase,np.zeros(n(.26)),telefono])
    solos=[]
    for nombre,inicio,dur,pico in datos['efectos']:
        a=read(E/(nombre+'.wav'),mono=False)
        assert len(a)==n(dur)
        paste(y,a,inicio)
        solos.append((nombre,a))
    print('Error máximo de la suma de pistas dBFS',level(peak(y-x)))
    aislados(version,solos)
    mono=filt(x.mean(axis=1),[350,7000],order=4)
    preview('movil'+version,norm(mono)*.82)
    preview('bucle'+version,np.concatenate([x[-n(3.6):],x[:n(1.27)]]))
if __name__=='__main__':
    if sys.argv[1]=='antes':
        import efectos
        aislados('antes',[(nom,x) for nom,t,x in efectos.crear()])
    else: pruebas(sys.argv[1])
