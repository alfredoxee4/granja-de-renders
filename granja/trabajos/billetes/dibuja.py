# dibuja.py ESCENA CUADROS SALIDA : reparte los cuadros de cada escena; deja c_0000.png ...
import sys, os, time
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'.'); esc,cua,sal=sys.argv[1:4]; sal=os.path.abspath(sal); os.makedirs(sal,exist_ok=True)
CUADROS=[k for p in cua.split(',') for k in range(int(p.split('-')[0]),int(p.split('-')[-1])+1)]
NUBES={'nube':dict(NW='800',NH='534',NS='48'),'rayo':dict(NW='480',NH='320',NS='24',RAYO='1')}
# segundo de la lluvia en el cuadro 0, tamano, muestras y recorte (en pixeles del video)
SALA={'acerca':(-1.50,2.5,'28','500,500,930,1290'),'franja':(-1.50,2.5,'28','500,1280,930,1400'),'sala':(-.20,1.0,'32',''),'final1':(8.13,1.45,'28','100,460,920,1860'),'final2':(10.6,1.7,'28','150,540,870,1720'),'final3':(13.5,2.0,'40','300,640,900,1707')}
if esc in NUBES:
    os.environ.update(NUBES[esc]); import nube as M; T=lambda k:k/30*1.4
else:
    t0,p,m,c=SALA[esc]; os.environ.update(PCT=str(p),MUE=m,CAJA=c,T0=str(t0),GUION='guion_sala',TEX='billete_granja.png'); import escena as M; T=lambda k:t0+k/60
for k in CUADROS:
    r=os.path.join(sal,f'c_{k:04d}.png')
    if os.path.exists(r): continue
    a=time.time(); M.cuadro(T(k),r[:-4]+'_.png'); os.replace(r[:-4]+'_.png',r); print(esc,k,round(time.time()-a,1),flush=True)
