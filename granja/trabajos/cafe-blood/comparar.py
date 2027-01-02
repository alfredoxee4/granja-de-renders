"""Ejecuta el lector de Bloodshot y verifica la salida de Cycles CPU contra el patrón GPU."""
import sys, time, tempfile, gzip, json, shutil, hashlib
from pathlib import Path
import numpy as np, bpy
from fotografia import armar
from PIL import Image

D=Path(__file__).resolve().parent
def cuadros(cadena):
    out=[]
    for pedazo in cadena.split(','):
        a,*b=map(int,pedazo.split('-'))
        out.extend(range(a,(b or [a])[0]+1))
    assert out and min(out)>=0 and max(out)<360 and len(out)==len(set(out))
    return sorted(out)
def comprobar(nombre,lista,salida,solo_montaje=False):
    v={'Base':0,'Texturas':1}[nombre]
    config=json.loads((D/'trabajo.json').read_text())
    assert bpy.app.version_string.startswith('5.3.1')
    patron=np.load(D/'referencia.npz',allow_pickle=False)['bgr'][v]
    assert patron.shape==(360,48,27,3)
    salida.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        dat=Path(tmp)/f'cafe-{v}.dat'
        with gzip.open(D/(dat.name+'.gz'),'rb') as fd,dat.open('wb') as wr:
            shutil.copyfileobj(fd,wr)
        assert hashlib.sha256(dat.read_bytes()).hexdigest()==config['sha256'][nombre]
        s=armar(v,lista,config['muestras'],tmp,False)
        s.cycles.device='CPU'
        s.cycles.seed=config['semilla']
        assert s.render.fps==config['fps'] and s.frame_start==0 and s.frame_end==359
        assert len([o for o in s.objects if o.type=='MESH' and o.name[:2].isdigit()])==71
        assert len(bpy.data.images)==26*v
        assert s.render.resolution_x==config['ancho'] and s.render.resolution_y==config['alto']
        for f in lista:
            t=time.monotonic()
            s.frame_set(f)
            assert np.isfinite(np.array(s.camera.matrix_world)).all()
            if solo_montaje: continue
            dest=salida/f'c_{f:04d}.png'
            s.render.filepath=str(dest)
            bpy.ops.render.render(write_still=True)
            with Image.open(dest) as im:
                assert im.size==(1080,1920) and im.mode=='RGB'
                pixels=np.asarray(im)
                thumb=pixels.reshape(48,40,27,40,3).mean(axis=(1,3))[:,:,::-1]
            delta=np.abs(thumb-patron[f])
            print('CONTROL',nombre,f,'error_medio',round(delta.mean(),4),'p99',round(np.percentile(delta,99),3),'segundos',round(time.monotonic()-t,2),flush=True)
            if delta.mean()>4 or np.percentile(delta,99)>25:
                raise RuntimeError(f'{nombre} {f} no coincide con la referencia de GPU')
if __name__=='__main__':
    comprobar(sys.argv[1],cuadros(sys.argv[2]),Path(sys.argv[3]),'--solo-montaje' in sys.argv)
