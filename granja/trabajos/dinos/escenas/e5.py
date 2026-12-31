"""Los cuatro se inflan sobre el plato real y descubren la salsa."""
from e1 import *

# Cuatro alturas del plato. Las colas se despliegan hacia el espacio
# que va dejando libre el anterior, sin cruzar el borde de la salsera.
MARCA={
    1:(5.56,-3.13, 14,.78),
    2:(4.84, 3.18, -5,.78),
    3:(1.91,  .06,180,.75),
    4:(2.72, 6.88,188,.78),
}
def escena():
    N=125;sc,floor=real(5,N,96)
    for i,oj,br in [(1,9,30),(2,19,39),(3,27,47),(4,37,66)]:
        x0,y0,yw,tam=MARCA[i];ori=1 if cos(rad(yw))>0 else -1
        d=actor(sc,i,floor,eye=1.11,scale=tam)
        for f in range(1,N+1):
            up=ramp(f,br,br+15);vivo=ramp(f,br+1,br+13)
            q=jump(f,br-1,br+16);sac=ramp(f,br+19,br+24)*(1-ramp(f,br+30,br+37))
            mi=ramp(f,br+30,br+44);lago=ramp(f,98+i*2,112+i*2)
            mir=sin((f-br-30)*.16+i)*mi*(1-lago)
            aparta=1-ramp(f,53,67) if i==1 else 1-ramp(f,69,84) if i in (2,3) else 0
            x=x0-(1.73 if i==1 else .85 if i==2 else -.94)*aparta
            y=y0-(1.98 if i==1 else .22 if i==2 else -.44)*aparta
            if i==1:
                x+=.45*pulse(f,41,6)-.625*ramp(f,51,61)*(1-ramp(f,76,91))
                x+=.17*ramp(f,57,64)*(1-ramp(f,75,86))
                y-=1.32*pulse(f,41,6)
            if i==2:
                y-=.23*pulse(f,66,8)
                x+=.28*ramp(f,55,64)*(1-ramp(f,73,84))+.39*pulse(f,74,8)
                y-=.24*ramp(f,68,74)*(1-ramp(f,79,85))
            espacio=ramp(f,54,62)*(1-ramp(f,75,86))
            if i==3:
                x-=.94*aparta*ramp(f,54,62)+.1*pulse(f,70,6)+.22*ramp(f,103,119)
                y-=.64*pulse(f,52,6)+.33*espacio+.16*ramp(f,103,119)
            if i==4:
                # Saltar hacia el hueco blanco del plato, a la derecha de la mano.
                x+=1.64*ramp(f,66,75)*(1-ramp(f,79,99))
                y+=.20*pulse(f,76,7)
            yaw=yw+(-18 if i==1 else -4 if i==3 else 4)*aparta
            anda=sin(f*.57)*4*aparta
            pose(d,f,x+.037*sac*sin(f*1.8),y,yaw+2*mir+ori*2*lago,
                 roll=-ori*((39 if i==1 else 22 if i==2 else 24)+2*mi-(9 if i==1 else 14 if i==2 else 24)*aparta)+5*sac*sin(f*1.5),pitch=2*up+2*lago,
                 z=(.64 if i==4 else .96)*q+.156*jump(f,br+16,br+23),
                 neck=(14 if i==3 else 3)*up+5*mir+5*lago-(15*pulse(f,76,8) if i==4 else 0),head=3*up+3*mir+3*lago,
                 turn=9*mir+11*lago*ori,tail=6*sac*sin(f*1.5)+5*up*sin(f*.12+i)+(19*pulse(f,80,8) if i==4 else 0),
                 apoyo=.67 if i!=1 else 0,step=9*q+anda+4*sac*sin(f*1.5),escala=1+.054*pulse(f,br+13,4)-.05*pulse(f,br+16,3)-(.077*espacio if i==3 else 0),
                 eye=ramp(f,oj,oj+7)*blink(f,oj+13,br+6,br+28,br+52),
                 flat=1-up,brota=vivo,exact=f<oj-1)
    finish(sc,5)
if __name__=='__main__':escena()
