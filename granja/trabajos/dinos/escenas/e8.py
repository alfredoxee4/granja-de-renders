"""El único que escapó: el chiquito se esconde junto a la bolsa, suspira, se duerme… y se abre la puerta."""
from congelador import *
import congelador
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
        a=ramp(f,320,342);at(e,f,(4.07+.16*sin(f*.35)*a,-20,6.02-11*(1-a)+.12*sin(f*.5)*a));key(e,'rotation_euler',f,(0,rad(3*sin(f*.22)*a),0))
def escena():
    sc,cam=setup(8,N,(.012,.026,.055))
    MONT[:]=[(-1,20,10,3.0),(-15,14,9,5.),(17,17,8,4.6),(9.2,5.5,3.6,1.7),(-9,1,5,1.4),(15,-6,6,2.0),(-16,-10,7,2.4)]
    congelador.PASO=(-1.1,12.1,-7.7,7.7)
    nieve_azul=nieve()
    nieve_azul.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.545,.677,.828,1)
    piso(sc,nieve_azul,y=(-34,46));bolsa(sc,(-11.25,15.5,-2.4),yaw=13,roll=-9,tilt=9,w=18.);frio(sc,.37,44)
    area(sc,'Relleno',(8,-26,14),(1,2,3),12,3900,(.72,.83,1.))
    area(sc,'Rebote de la puerta',(-4,-8,10),(2.6,4.,2),8,1600,(1,.88,.78))
    area(sc,'Ribete de hielo',(9,11,7),(2.6,4.,2),5,1030,(.74,.883,1))
    niebla(sc,30,12,.40,(.10,.19,.32),1.6,1,N);niebla(sc,-4,4,.07,(.25,.4,.6),3,3,N,.09)
    copos(sc,260,N,((-16,-18,0),(18,34,22)),(-2.2,-.6,-1.9),(.03,.075),nace=270);copos(sc,14,N,((-5,-13,1),(7,-8,9)),(-1.6,-.4,-1.6),(.04,.07),2,nace=270)
    # la puerta: luz cálida que entra por la derecha y sombra de la niña con la boca abierta
    p=area(sc,'Puerta',(4,-70,10),(4,40,8),.68,1,(1.,.80,.55));p=p or [o for o in sc.objects if o.name.startswith('Puerta')][0]
    b=area(sc,'Puerta suave',(22,-26,20),(1,4,2),16,1,(1.,.84,.64));b=b or [o for o in sc.objects if o.name.startswith('Puerta suave')][0]
    for f in range(297,N+1):
        a=ramp(f,306,323);key(p.data,'energy',f,1+71900*a);key(b.data,'energy',f,1+985*a)
    p.data.energy=b.data.energy=1
    for o in (p,b):o.data.keyframe_insert('energy',frame=1);o.data.keyframe_insert('energy',frame=296)
    nina(sc)
    bpy.data.objects['Nina'].scale=(.665,)*3
    for o in bpy.data.objects['Nina'].children:o.visible_camera=False
    d=actor(sc,4,cold=True,eye=1.105);escarcha(d,.588,.82,.28)
    # Al dormir, las tres curvas del cuello llevan el morro al costado
    # y la punta de la cola se acerca desde el otro lado.
    sueno={'cuello':(23.36,-47.72,9.22),'arco':(22.83,-54.04,33.29),
           'nuca':(16.11,-48.08,-24.92),'cabeza':(20.78,-.25,-92.),
           'cola1':(-42,0,-6),'cola2':(-53,0,0),'cola3':(-62,0,-9)}
    for f in range(1,N+1):
        run=1-ramp(f,52,64);t=f/60
        x=k(f,(1,11.6),(39,5.28),(65,2.6),(82,2.83),(100,2.75))
        y=k(f,(1,-5.8),(35,-.6),(60,3.95),(84,4.65),(104,4.82))
        yaw=k(f,(1,151),(38,153),(60,170),(88,216),(106,207),(162,210),(198,192))
        c=sin(22*t)*run;v=cos(22*t)*run;back=pulse(f,96,10)
        suspiro=ramp(f,140,156)*(1-ramp(f,158,176));duerme=ramp(f,160,191)
        resp=(.5-.5*cos((f-184)*2*pi/64))*ramp(f,184,203)
        susto=ramp(f,320,326)
        giro=13*pulse(f,116,11)-12*pulse(f,134,9)
        despierto={'cuello':(.3*giro,0,-6*run-4*suspiro),'arco':(.12*giro,0,-2*run-2*suspiro),
                   'nuca':(.1*giro,0,-run),'cabeza':(.48*giro,0,-3-6*suspiro),
                   'cola1':(0,0,6*c+3*sin(f*.08)),'cola2':(0,0,6*c),'cola3':(0,0,4*c)}
        mezcla={h:tuple(a*(1-duerme)+b*duerme for a,b in zip(despierto[h],sueno[h])) for h in sueno}
        if 0<duerme<1:
            # El cuello se curva hacia el costado. Compensar en la nuca el
            # ladeo acumulado para no esconder los ojos bajo el hocico.
            giro_total=Matrix.Identity(3)
            for articulacion in ('cuello','arco','nuca','cabeza'):
                local=Euler(tuple(rad(v) for v in mezcla[articulacion]),'XYZ')
                giro_total=giro_total@local.to_matrix()
            angulo=atan2(-giro_total[0][2],giro_total[0][0])
            peso=.94*ramp(duerme,0,.22)*(1-ramp(duerme,.84,1))
            ajuste=local.to_matrix()@Matrix.Rotation(angulo*peso,3,'Y')
            mezcla['cabeza']=tuple(degrees(v) for v in ajuste.to_euler('XYZ',local))
        mezcla['cabeza']=tuple(u+v_ for u,v_ in zip(mezcla['cabeza'],(0.,0.,4*susto)))
        pose(d,f,x,y,yaw,roll=1.85*pulse(f,238,14)*sin(f*.55)+3*c+2*sin(f*.9)*back,
             pitch=2*run+2*suspiro,z=.245*v*v+.081*back,extra=mezcla,encoge=.45*duerme,
             step=24*c+5*sin(f*1.1)*back,aire=.17*v,
             eye=blink(f,70,108,146)*(1-ramp(f,160,174))+ramp(f,320,330)*(1-.34*pulse(f,347,4)),
             one=-1 if f>=318 else 0,base=-.029,escala=1+.026*suspiro+.014*resp*(1-susto))
        u=ramp(f,65,124);cierre=ramp(f,155,208);luz=ramp(f,306,352)
        cx=x+.35*run-.21*(1-run)+.53*cierre;cy=y-.69*cierre
        look(cam,(cx+.27,cy-18.7+3.2*cierre,6.6-.98*u-.34*cierre),
             (cx,cy,1.12+.28*u-.81*cierre+.86*ramp(f,317,346)),
             lens=26.3+.32*u+4.12*cierre-.71*luz,fstop=.135+.62*luz,focus=(x,y-1.55*cierre-.98*u,2-.8*cierre),f=f)
        cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
    finish(sc,8)
if __name__=='__main__':escena()
