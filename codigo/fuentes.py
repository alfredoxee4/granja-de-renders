"""Extraer solo pistas de audio a trabajo/sonido para el montaje y la escucha."""
from base import *
def cargar(i):
    p=W/('fuente'+str(i)+'.wav')
    if not p.exists():
        origen=next((P/'escenas').glob(f'{i}_*.mp4')) if i else clip('Video_267440')
        x=read(origen)
        sf.write(p,x,F,'FLOAT')
    return read(p)
if __name__=='__main__':
    for i in range(7):
        x=cargar(i)
        if not i: continue
        e=np.sqrt((x[:len(x)//480*480].reshape(-1,480)**2).mean(1))
        print(i,'10ms más fuertes',[(int(j),round(level(e[j]))) for j in S.find_peaks(e,distance=10,prominence=e.max()*.05)[0][:22]])
        print('100ms',*[round(level(rms(x[j:j+4800]))) for j in range(0,len(x),4800)])
