"""La era de hielo: cuatro nuggets muy dignos en fila por la nieve del congelador."""
from congelador import *
N=120;YAW=-117.;U_=np.array([cos(rad(YAW)),sin(rad(YAW))])
def escena():
    sc,cam=setup(3,N,(.030,.060,.115))
    MONT[:]=[(3,39,13,3.4),(-17,30,11,5.5),(20,24,10,4.2),(-12,8,5,1.6),(15,4,6,1.8),(-20,-4,8,3),(26,44,12,8)]
    nv=nieve();piso(sc,nv);bolsa(sc,(-5.,39,-2.0),yaw=9,roll=-7,tilt=11);frio(sc)
    area(sc,'Relleno',(9,-30,16),(0,2,3),14,5200,(1.,.94,.84))
    niebla(sc,46,14,.42,(.20,.34,.52),2.6,1,N);niebla(sc,24,7,.13,(.24,.40,.60),4.2,2,N,.07);niebla(sc,-6,5,.10,(.35,.5,.7),7,3,N,.09)
    copos(sc,800,N,((-22,-24,0),(20,44,28)),(-30,-6,-7),(.05,.13));copos(sc,26,N,((-9,-22,0),(9,-14,14)),(-19,-2,-4),(.05,.12),2)
    L=[(6,0,0,1.3),(5,8.4,-.5,1.25),(1,16.0,.25,1.2),(4,21.6,.55,1.45)]
    for j,(i,atras,lado,eye) in enumerate(L):
        d=actor(sc,i,None,True,1,eye);escarcha(d);chico=i==4;ph=j*1.9
        for f in range(1,N+1):
            s=(f-1)/60*6.6-atras;resb=ramp(f,58,66)*(1-ramp(f,92,104)) if chico else 0
            s+=(-1.3*resb if chico else 0);x,y=U_*s+np.array([-U_[1],U_[0]])*lado+np.array([-1.7,3.0])
            w=(10.5 if not chico else 15)*(1 if not chico else 1+.9*resb);c=sin(w*f/60+ph);c2=abs(cos(w*f/60+ph))
            pose(d,f,float(x),float(y),YAW+(26*sin((f-58)*.21)*resb),roll=3.2*c+(17*sin((f-58)*.33)*resb),pitch=2+1.2*c2+(-13*pulse(f,66,9)+11*pulse(f,82,9) if chico else 0),z=.10*c2,
                 neck=9+2.5*c2-(9*resb),head=6-3*c2,turn=(8*sin(f*.045+j*1.3)),tail=7*sin(w*f/60+ph+.8)+4,step=27*c*(1+.35*resb),eye=blink(f,24+j*17,95+j*7)*(1+.12*resb),base=float(H(x,y))-.10)
    for f in range(1,N+1):
        s=(f-1)/60*6.6;b=U_*s;look(cam,(b[0]+1.25-f*.004,b[1]*.97-17.8,5.6+.05*sin(f*.21)),(b[0]+1.0,b[1]*.97+9,2.3),lens=25,fstop=5.6,focus=(b[0]-1.7,b[1]+3,2),f=f)
    cam.data.dof.aperture_fstop=.5
    finish(sc,3)
if __name__=='__main__':escena()
