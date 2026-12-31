"""Se quedan tiesos, vuelven a su forma real en el aire y caen de lado."""
from e1 import *
def escena():
    N=96;sc,floor=real(7,N,545)
    for i,x0,y0,yw,ca,tam in [(1,4.06,-4.89,-6,51,.793),(2,4.23,3.60,-4,54,.742),
                               (3,2.36,-.65,3,58,.736),(4,1.54,7.03,3,76,.733)]:
        d=actor(sc,i,floor,scale=tam,eye=1.18)
        for f in range(1,N+1):
            t=f-ca
            vuelta=ramp(t,-2,7)
            # La última fase de la caída es balística. El contorno está
            # completamente recogido dos cuadros antes de llegar al plato.
            brota=1-ramp(t,-2,5)
            alto=(1.42 if i==3 else .48)*jump(t,-4,7)
            reb=.123*jump(t,7,12)
            sus=pulse(t,-3,3)
            w=sin(f*.415+i*1.7)
            a=1-ramp(t,-11,-6)
            andar=ramp(f,4+i*2,25+i*3)*(1-ramp(f,36+i*2,49+i) if i!=3 else 1)
            curva=andar if i!=3 else ramp(f,14,34)
            x=x0+({1:5.57,2:5.04,3:6.01,4:5.10}[i]-x0)*curva
            y=y0+.06*w*a-(.52*ramp(f,49,57) if i==3 else .39*curva if i==2 else 0)
            tarde=pulse(f,66,5)-.84*pulse(f,71,4) if i==4 else 0
            pose(d,f,x,y,yw+(7 if i==1 else -5)*curva,roll=-21+2*w*a,pitch=1.5+5*sus,
                 z=alto+reb+.06*w*w*andar,neck=(11 if i==3 else 3)+5*w*a+7*sus,
                 head=5+4*sus,turn=21*tarde,tail=6*w*a,step=18*w*andar,
                 aire=.14*cos(f*.415+i*1.7)*andar,eye=blink(f,20+i*6) if t<1 else 0,
                 flat=vuelta,brota=brota,exact=t>=12)
    finish(sc,7)
if __name__=='__main__':escena()
