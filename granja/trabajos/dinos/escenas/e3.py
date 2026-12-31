"""El desfile en la nieve, con el más pequeño resbalando al final."""
from congelador import *
import congelador
N=120
def escena():
    sc,cam=setup(3,N,(.21,.32,.48))
    MONT[:]=[(4,34,11,5),(-18,22,10,6.8),(17,22,10,4.2),(-15,8,6,2.45),(14,0,6,2.4),(-20,-8,9,2.7),(17,-17,9,4.6),(-11,-26,6,3.9),(5,-32,8,4.6)]
    congelador.PASO=(-9.4,9.4,-14.2,14.2)
    cristal=nieve()
    cristal.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.435,.553,.68,1)
    piso(sc,cristal,x=(-45,45),y=(-54,70))
    bolsa(sc,(-10,37.5,-1.65),yaw=14,roll=-8,tilt=10,w=20)
    frio(sc,.61)
    area(sc,'Relleno',(10,-22,23),(0,1,1.6),14,6080,(1.,.927,.815))
    area(sc,'Reflejo en el hielo',(-16,-7,18),(-2,-6,1),9,2840,(1,.978,.952))
    area(sc,'Borde',(4,17,10),(0,0,2),8,3160,(.71,.86,1))
    niebla(sc,28,9,.32,(.36,.53,.73),2.6,1,N)
    niebla(sc,17,4,.19,(.44,.61,.78),4.2,2,N,.07)
    copos(sc,480,N,((-24,-24,0),(21,38,29)),(-19,-5,-7),(.024,.071))
    copos(sc,24,N,((-12,-29,10),(10,-10,28)),(-15,-2,-4),(.033,.075),2)
    # La fila cruza una diagonal de la nieve. El recorrido de la cámara
    # mantiene separados hocicos y colas incluso en la zancada más larga.
    for j,(i,xx,yy) in enumerate([(6,-3.18,-11.4),(5,-1.22,-3.84),(1,1.36,3.96),(4,3.42,11.53)]):
        d=actor(sc,i,cold=True,eye=1.11 if i!=4 else 1.15)
        escarcha(d,.57,.79,.33)
        for f in range(1,N+1):
            paso=(f-60)*.076
            resb=ramp(f,58,66)*(1-ramp(f,92,104)) if i==4 else 0
            x=xx-paso+.71*resb;y=yy-.296*paso+.27*resb
            ph=f*(.214 if i==4 else .164)+j*1.96+resb*1.48
            c=sin(ph);pata=cos(ph)
            pose(d,f,x,y,(189 if i==6 else 194)+7*sin(f*.216)*resb,roll=7+2.2*c+9*sin((f-58)*.33)*resb,
                 pitch=1-10*pulse(f,66,9)*(i==4)+9*pulse(f,82,9)*(i==4),
                 neck=(9 if i==5 else 8 if i==6 else 2)+2.5*pata-8*resb,head=3-3*pata,
                 turn=5*sin(f*.054+j*1.3),tail=10*sin(ph+.8)+3,curva=5*c,
                 step=(14 if i==1 else 22)*c*(1+.28*resb),aire=.128*pata,
                 eye=blink(f,24+j*17,95+j*7),base=-.041)
    for f in range(1,N+1):
        paso=(f-60)*.076;a=ramp(f,1,N);x=-paso-.32-.49*(a-.5);y=-.296*paso
        # Mantener visibles las pisadas de quien abre la fila sobre los dos renglones.
        look(cam,(x,y-55.6,41.92),(x,y,-5.57),38.1,.26,(x,y,2),f)
    finish(sc,3)
if __name__=='__main__':escena()
