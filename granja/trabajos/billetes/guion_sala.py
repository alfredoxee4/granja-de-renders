# lluvia grande. Segundo 0 = la nube revienta. El mismo guion sirve para el acercamiento (antes de 0), la sala entera y las tomas del final (piso ya cubierto)
import numpy as np, lluvia as Q
ZONA1=(655,838,765,940,3.9); ZONA2=(530,796,660,915,3.9); ZONA3=(372,838,436,912,3.9)
HUECO=[(470,1385),(770,1370),(800,1600),(470,1600)]
ZONA8=(620,885,815,1045,3.9); ZONAS9=[(600,880,745,1035,3.9),(290,880,425,1045,3.9),(450,900,565,1015,3.9)]
def chorro(r,ts,px=(752,800),prof=3.70):                             # la nube escupe billetes hacia arriba, como cotufas, y flotan hasta el piso
    n=len(ts); o=Q.rayo_px([px],prof)[0]; m=n*400; de=r.random(m)<.80; vx=np.where(de,r.uniform(.25,1.25,m),-r.uniform(.9,1.5,m)); v=np.stack([vx,-r.uniform(.35,1.5,m),r.uniform(1.5,3.0,m)],1)
    tau=r.uniform(.30,.46,m); vt=r.uniform(.62,1.0,m); p0=o+r.normal(0,1,(m,3))*[.10,.04,.02]; d=v[:,:2]*.16; b=Q.Billetes(r,p0,v,np.zeros(m),vt,tau,d); p,_=Q.proy(np.concatenate([b.fin[:,:2],np.zeros((m,1))],1))
    ok=(Q.dentro(p,[(560,1345),(800,1345),(830,1240),(1085,1245),(1085,1560),(560,1560)])); k=np.where(ok)[0][:n]; return Q.Billetes(r,p0[k],v[k],np.asarray(ts,float)[:len(k)],vt[k],tau[k],d[k])
def lluvias():
    r=np.random.default_rng(12); g=Q.PISO_FIN
    ts=np.concatenate([.85*r.beta(1.5,2.2,230),r.uniform(.4,3.6,270),r.uniform(3.6,6.4,90)])
    a=Q.del_techo(r,ts,g).evitar([ZONA1,ZONA2],-.2,2.2,46,40).evitar([ZONA1,ZONA2,ZONA3],2.2,3.9,20,16)
    h=Q.del_techo(r,r.uniform(3.6,6.2,60),HUECO)                                                             # tapa el claro del centro cuando ya no se ve (entre la sala y el final)
    j=Q.del_techo(r,r.uniform(6.9,9.9,30),g).evitar([ZONA8],8.1,10.4,14,12); k=Q.del_techo(r,r.uniform(10.35,12.4,22),g).evitar(ZONAS9,10.5,12.8,12,10)   # los ultimos billetes sueltos del final
    b=Q.estallido(r,74,(738,790),3.74,0,g).evitar([ZONA1,ZONA2],0,2.2,40,34)
    c=Q.en_arbol(r,np.sort(r.uniform(.12,3.0,34))); d=Q.del_techo(r,r.uniform(.2,2.6,10),Q.FONDO); e=Q.cerca(r,[.26,.46,.80,1.12,1.50,1.95,2.35,2.80],[-1,1,-1,1,1,-1,1,-1])
    f=chorro(r,np.concatenate([[-1.40,-1.36,-1.31],np.linspace(-1.24,-.16,17)])).evitar([ZONA1],-1.5,1.6,20,14).evitar([ZONA2],-1.5,1.6,6,6)
    l=Q.del_techo(r,r.uniform(3.8,6.0,5),[(548,1650),(628,1650),(628,1722),(548,1722)]); m=Q.del_techo(r,r.uniform(3.8,6.0,4),[(585,1785),(660,1785),(660,1850),(585,1850)])   # tapa los dos huecos oscuros de la montana
    return [a,b,c,d,e,f,h,j,k,l,m]
