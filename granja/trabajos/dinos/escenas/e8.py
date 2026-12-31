"""El único que escapó: el chiquito se esconde junto a la bolsa, suspira, se duerme… y se abre la puerta."""
from congelador import *
N=352
def nina(sc):
    # silueta de niña rugiendo, con las manos de garra; queda detrás de la cámara y solo se ve su sombra en la pared
    m=mat('Silueta',(0,0,0),1);e=empty(sc,'Nina');e.scale=(.74,)*3;q=lambda n,p:mesh(sc,n,[(x,0,z) for x,z in p],[tuple(range(len(p)))],m,e)
    circ=lambda x,z,a,b,n=28:[(x+a*cos(t*2*pi/n),z+b*sin(t*2*pi/n)) for t in range(n)]
    q('cabeza',circ(0,3.3,1.05,1.25));q('pelo',[(-1.25,3.6),(-1.0,4.5),(0,4.95),(1.0,4.5),(1.25,3.6),(1.5,2.4),(1.3,1.6),(1.65,.6),(1.1,.2),(-1.1,.2),(-1.65,.6),(-1.3,1.6),(-1.5,2.4)]);q('cuerpo',[(-1.7,1.0),(1.7,1.0),(1.5,-9),(-1.5,-9)])
    def tubo(n,a,b,r1,r2):
        a,b=np.array(a),np.array(b);d=(b-a)/np.linalg.norm(b-a);v=np.array([-d[1],d[0]]);q(n,[tuple(a+v*r1),tuple(b+v*r2),tuple(b+d*r2*.8),tuple(b-v*r2),tuple(a-v*r1)])
    for s_ in (-1,1):
        tubo('brazo',(s_*1.4,.6),(s_*3.0,1.2),.5,.42);tubo('antebrazo',(s_*2.9,1.0),(s_*3.05,3.2),.42,.32);q('mano',circ(s_*3.05,3.5,.52,.5))
        for i,a in enumerate((-38,-13,12,37)):
            c=np.array([s_*3.05,3.6]);u=np.array([sin(rad(a)),cos(rad(a))]);tubo('dedo',c+u*.3,c+u*1.12,.15,.11);tubo('uña',c+u*1.08,c+u*1.12+np.array([-s_*.28,-.12])+u*.18,.10,.05)
    for f in range(1,N+1):
        a=ramp(f,320,342);at(e,f,(4.95+.18*sin(f*.35)*a,-20,8.3-11*(1-a)+.12*sin(f*.5)*a));key(e,'rotation_euler',f,(0,rad(3*sin(f*.22)*a),0))
def escena():
    sc,cam=setup(8,N,(.012,.026,.055))
    MONT[:]=[(-1,20,10,3.0),(-15,14,9,5.),(17,17,8,4.6),(9.2,5.5,3.6,1.7),(-9,1,5,1.4),(15,-6,6,2.0),(-16,-10,7,2.4)]
    piso(sc,nieve(),y=(-34,46));bolsa(sc,(-5.2,11.5,-.9),yaw=13,roll=-9,tilt=9,w=17.);frio(sc,.30,44)
    area(sc,'Relleno',(8,-26,14),(1,2,3),9,3000,(.62,.80,1.))
    niebla(sc,30,12,.40,(.10,.19,.32),1.6,1,N);niebla(sc,-4,4,.07,(.25,.4,.6),3,3,N,.09)
    copos(sc,260,N,((-16,-18,0),(18,34,22)),(-2.2,-.6,-1.9),(.03,.075),nace=270);copos(sc,14,N,((-5,-13,1),(7,-8,9)),(-1.6,-.4,-1.6),(.04,.07),2,nace=270)
    # la puerta: luz cálida que entra por la derecha y sombra de la niña con la boca abierta
    p=area(sc,'Puerta',(4,-70,10),(4,40,8),1.7,1,(1.,.80,.55));p=p or [o for o in sc.objects if o.name.startswith('Puerta')][0]
    b=area(sc,'Puerta suave',(22,-26,20),(1,4,2),16,1,(1.,.84,.64));b=b or [o for o in sc.objects if o.name.startswith('Puerta suave')][0]
    for f in range(297,N+1):
        a=ramp(f,306,323);key(p.data,'energy',f,1+88000*a);key(b.data,'energy',f,1+2300*a)
    p.data.energy=b.data.energy=1
    for o in (p,b):o.data.keyframe_insert('energy',frame=1);o.data.keyframe_insert('energy',frame=296)
    nina(sc)
    d=actor(sc,4,None,True,1,1.5);escarcha(d,.54,.82,.6)
    for f in range(1,N+1):
        run=1-ramp(f,52,64);t=f/60
        x=k(f,(1,8.2),(34,5.2),(60,2.6),(82,2.75),(100,2.75));y=k(f,(1,-10.5),(34,-1.5),(58,4.2),(84,5.2),(104,5.75));yaw=k(f,(1,112),(34,118),(56,150),(64,150),(88,250),(104,238),(270,238))
        w=22;c=sin(w*t)*run;c2=abs(cos(w*t))*run;back=pulse(f,96,10)
        peek=pulse(f,122,12);suspiro=ramp(f,140,156)*(1-ramp(f,158,176));duerme=ramp(f,162,184)*(1-ramp(f,318,324))
        resp=.5-.5*cos((f-176)*2*pi/64) if f>176 else 0
        susto=ramp(f,320,325)
        pose(d,f,x,y,yaw,roll=2.5*pulse(f,238,14)*sin(f*.55)+5*c+3*sin(f*.9)*back+7*duerme,pitch=4*run+2*suspiro-3*duerme,z=.45*c2+.12*back,
             neck=10*run+10*suspiro-7*duerme+7*susto,head=4+7*suspiro-9*duerme+6*susto,turn=(26*pulse(f,116,11)-24*pulse(f,134,9))+4*susto,tail=16*c+4*sin(f*.08)*(1-run),step=36*c+6*sin(f*1.1)*back,
             eye=(blink(f,70,108,146)*(1-ramp(f,160,174))+0*duerme if f<318 else 0)+0,base=float(H(x,y))-.10)
        s=1+.030*suspiro-.028*ramp(f,158,172)+.010*resp*(f<320)
        ar=d['ar'];ar.scale=(1/sqrt(s),1/sqrt(s),s);ar.keyframe_insert('scale',frame=f)
        if f>=318:                       # un solo ojo, el que mira a la cámara
            ab=ramp(f,320,330)*(1-.45*pulse(f,347,3))*1.12
            for o,sg,mb in d['ojos']:
                v=ab if o['fuera']==LADO else .0
                o.matrix_basis=mb@Matrix.Rotation(rad(-90+v*140)*o['fuera'],4,'X');o.keyframe_insert('rotation_euler',frame=f)
    for f in range(1,N+1):
        a=ramp(f,40,175);q=ramp(f,306,354);look(cam,(5.4-2.0*a+.10*sin(f*.03),-17.5+7.2*a-.5*q,5.2-1.1*a),(1.0+2.0*a,5.5,3.6-.7*a-.15*q),lens=27+5*a,fstop=.6,focus=(2.8,5.3,2.5),f=f)
    finish(sc,8)
LADO=1.0
if __name__=='__main__':escena()
