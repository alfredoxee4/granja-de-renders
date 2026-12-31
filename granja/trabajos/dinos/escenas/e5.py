"""«Cuando despertaron, todo era blanco.» Los cuatro nuggets del plato de Avril abren un ojo, se paran y miran alrededor."""
from e1 import *
def escena():
    N=125;sc,floor=real(5,N,96)
    #    i  parado(x,y)  yaw0  yaw   ojo  brinco  tamaño de ojo
    L=[(1,1.95,-4.25,-65,-30,9,30,1.25),(2,4.4,1.75,0,14,19,39,1.25),(3,7.35,-.8,-135,-164,27,47,1.25),(4,2.9,4.9,180,194,37,66,1.4)]
    for i,x0,y0,yw0,yw,oj,br,eye in L:
        d=actor(sc,i,floor,eye=eye);s_=1 if cos(rad(yw))>0 else -1
        for f in range(1,N+1):
            up=ramp(f,br,br+15);q=jump(f,br-1,br+16);sac=ramp(f,br+19,br+24)*(1-ramp(f,br+30,br+37));mi=ramp(f,br+30,br+44);lago=ramp(f,98+i*2,112+i*2)
            mir=sin((f-br-30)*.16+i)*mi*(1-lago);izq=-1 if s_>0 else 1
            pose(d,f,x0+.05*sac*sin(f*2.2),y0,k(f,(br,yw0),(br+15,yw))+7*mir+izq*(-9)*lago*(-1),roll=-s_*31*up+9*sac*sin(f*1.5)+3*q,pitch=4*up+3*lago,z=1.05*q+.16*jump(f,br+16,br+23),
                 neck=9*up+7*mir+6*lago+8*pulse(f,br-3,5),head=5*up+3*mir+4*lago,turn=(15*mir+17*lago*izq*-1),tail=9*pulse(f,oj+3,6)*sin(f*.9)+7*sac*sin(f*1.5)+5*up*sin(f*.12+i),step=13*q+5*sac*sin(f*1.5),
                 eye=ramp(f,oj,oj+7)*blink(f,oj+13,br+28,br+52)*(1+.12*lago),flat=1-up,exact=f<oj-1,one=f<br+2)
    finish(sc,5)
if __name__=='__main__':escena()
