# lluvia grande. Segundo 0 = la nube revienta (249.95 del original). El mismo guion sirve para el acercamiento (antes de 0), la sala entera y las tomas del final (piso ya cubierto)
import numpy as np, lluvia as Q
BELLA=(655,838,765,940,3.9); MAMA=(530,796,660,915,3.9); ALVIN=(372,838,436,912,3.9)
def lluvias():
    r=np.random.default_rng(12); g=Q.PISO_FIN
    ts=np.concatenate([.85*r.beta(1.5,2.2,230),r.uniform(.4,3.6,270),r.uniform(3.6,6.4,90),r.uniform(6.4,9.3,16),r.uniform(9.6,10.9,4)])
    a=Q.del_techo(r,ts,g).evitar([BELLA,MAMA],-.2,2.2,46,40).evitar([BELLA,MAMA,ALVIN],2.2,3.9,20,16)
    b=Q.estallido(r,74,(738,790),3.74,0,g).evitar([BELLA,MAMA],0,2.2,40,34)
    c=Q.en_arbol(r,np.sort(r.uniform(.12,3.0,34))); d=Q.del_techo(r,r.uniform(.2,2.6,10),Q.FONDO); e=Q.cerca(r,[.26,.46,.80,1.12,1.50,1.95,2.35,2.80],[-1,1,-1,1,1,-1,1,-1])
    f=Q.estallido(r,9,(742,842),3.72,-1.30,[(560,1345),(800,1345),(830,1240),(1085,1245),(1085,1600),(560,1600)],vel=(.7,1.9),arriba=.25,dt=1.05).evitar([BELLA,MAMA],-1.4,1.5,34,26)
    return [a,b,c,d,e,f]
