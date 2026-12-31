"""«Cuando sienten peligro… se hacen los nuggets.» Avril levanta la vista y todos caen tiesos; el chiquito, tarde."""
from e1 import *
def escena():
    N=96;sc,floor=real(7,N,545)
    L=[(1,.95,-2.6,-65,128,51,1.4),(2,4.6,1.3,0,-8,54,1.4),(3,7.0,-3.0,-135,196,58,1.4),(4,2.6,5.2,180,172,76,1.7)]
    for i,x0,y0,yw0,yw,ca,eye in L:
        d=actor(sc,i,floor,eye=eye)
        for f in range(1,N+1):
            c=sat((f-ca)/7.)**1.6 if f<ca+7 else 1;reb=.16*jump(f,ca+7,ca+12) if f>ca+7 else 0;sus=pulse(f,ca-3,3);w=sin(f*.42+i*1.7);an=1-ramp(f,ca-9,ca-5)
            if i==1:x,y,yy,nk=x0+.1*w*an,y0,yw,-10+16*sin(f*.13)*an                          # asomado a la salsa
            elif i==2:x,y,yy,nk=x0-1.9*ramp(f,4,40)*1.,y0,yw,8+6*w*an
            elif i==3:x,y,yy,nk=x0-1.2*ramp(f,10,42),y0,yw,6+5*w*an
            else:x,y,yy,nk=x0+1.7*ramp(f,2,34)-.0,y0,yw-360*0+ (168-172)*0,12+5*w*an
            tarde=pulse(f,66,5)-.8*pulse(f,71,4) if i==4 else 0                                # mira a los demás antes de caer
            pose(d,f,x,y,k(f,(ca,yy),(ca+7,yw0)) if abs(yy-yw0)<200 else yy,roll=(3*w*an-(24 if cos(rad(yw))>0 else -24)*(1-c)),pitch=5,z=(.10+.35*(i==4)+.12*(i==3))*abs(w)*an+.30*sus+reb,neck=nk*(1-c)+12*sus,head=6*(1-c)+6*sus,turn=22*tarde,tail=6*w*an,step=20*w*an*(i!=1),
                 eye=(blink(f,20+i*6)*(1+.12*sus) if f<ca+3 else 0),flat=c,exact=f>=ca+12)
    finish(sc,7)
if __name__=='__main__':escena()
