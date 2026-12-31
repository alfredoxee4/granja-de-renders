"""El lago. Plano macro y cambio de foco a la toma de Avril."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from e1 import *
def vapor(sc,centro,ancho,alto,fin,amount=.12,color=(1,.92,.82),speed=.35):
    # Lámina de densidad muy baja. Desvanecer perímetro y distorsionar las columnas.
    m=bpy.data.materials.new('Condensación');m.use_nodes=True
    nt=m.node_tree;N=nt.nodes;link=nt.links.new
    c=N.new('ShaderNodeTexCoord').outputs['Generated']
    q=N.new('ShaderNodeVectorMath');q.operation='DISTANCE';link(c,q.inputs[0]);q.inputs[1].default_value=(.5,.5,.5)
    b=N.new('ShaderNodeMapRange');b.inputs[1].default_value=.1;b.inputs[2].default_value=.5;b.inputs[3].default_value=amount;b.inputs[4].default_value=0;link(q.outputs['Value'],b.inputs[0])
    mp=N.new('ShaderNodeMapping');link(c,mp.inputs[0]);mp.inputs[3].default_value=(4,1,1.6)
    key(mp.inputs[1],'default_value',1,(0,0,0));key(mp.inputs[1],'default_value',fin,(speed*.55,0,-speed))
    no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.2;no.inputs['Detail'].default_value=4;no.inputs['Distortion'].default_value=.7
    link(mp.outputs[0],no.inputs[0]);rr=N.new('ShaderNodeMapRange');link(no.outputs[0],rr.inputs[0]);rr.inputs[1].default_value=.43;rr.inputs[2].default_value=.67
    v=N.new('ShaderNodeMath');v.operation='MULTIPLY';link(b.outputs[0],v.inputs[0]);link(rr.outputs[0],v.inputs[1])
    a=N.new('ShaderNodeBsdfTransparent');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*color,1)
    mix=N.new('ShaderNodeMixShader');link(v.outputs[0],mix.inputs[0]);link(a.outputs[0],mix.inputs[1]);link(e.outputs[0],mix.inputs[2]);link(mix.outputs[0],N['Material Output'].inputs[0])
    o=mesh(sc,'Vaho',[(-ancho/2,0,-alto/2),(ancho/2,0,-alto/2),(ancho/2,0,alto/2),(-ancho/2,0,alto/2)],[(0,1,2,3)],m)
    o.location=centro;o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
def salsa(sc):
    porcelain=mat('Crema',(.537,.409,.304),.26,**{'Coat Weight':.24})
    # Pared continua, esquinas redondeadas y labio torneado.
    points=[];faces=[]
    for z,d in [(0,-.08),(3.55,0),(3.61,-.01),(3.65,-.05),(3.65,-.12),(3.61,-.16),(3.55,-.17),(.14,-.26)]:
        for x,y,a in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
            for i in range(17):
                t=rad(a+90*i/16);points.append((x*1.98+(.52+d)*cos(t),y*3.08+(.52+d)*sin(t),z))
    faces=[(j,j-j%68+(j+1)%68,j-j%68+(j+1)%68+68,j+68) for j in range(len(points)-68)]
    o=mesh(sc,'Salsera de cinco centímetros',points,faces,porcelain);o.data.shade_smooth()
    m=mat('Salsa rosada',(.74,.29,.08),.36,**{'Coat Weight':.24,'Coat Roughness':.16,'Subsurface Weight':.07,'Subsurface Scale':.045})
    nt=m.node_tree;N=nt.nodes;link=nt.links.new
    no=mist_noise(m,32,.004,.17)
    pat=N.new('ShaderNodeTexNoise');pat.inputs['Scale'].default_value=2.4;pat.inputs['Detail'].default_value=3;pat.inputs['Distortion'].default_value=2.3
    ramp1=N.new('ShaderNodeValToRGB');link(pat.outputs[0],ramp1.inputs[0])
    ramp1.color_ramp.elements[0].color=(.344,.052,.012,1);ramp1.color_ramp.elements[1].color=(.697,.209,.083,1)
    link(ramp1.outputs[0],N['Principled BSDF'].inputs[0])
    X,Y=np.meshgrid(np.linspace(-2.344,2.344,181),np.linspace(-3.46,3.455,240))
    R=np.hypot(X-.38,Y-.44);A=np.arctan2(Y-.44,X-.38)
    Z=3.34+.036*np.sin(R*8+A*2+.44*np.sin(4*X))*(1-np.exp(-5*R))+.016*np.sin(7*Y+X*2)+.085*np.exp(-11*np.minimum(2.35-np.abs(X),3.47-np.abs(Y)))
    Z-=np.maximum(0,np.hypot(np.maximum(np.abs(X)-1.98,0),np.maximum(np.abs(Y)-3.08,0))-.37)*3
    o=mesh(sc,'Remolino',np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[(j,j+1,j+182,j+181) for j in range(X.size-181) if j%181<180],m);o.data.shade_smooth()
    rng=random.Random(88);pepper=mat('Pimentón',(.26,.045,.012),.45)
    for i in range(70):
        u,v=rng.randrange(80,229),rng.randrange(7,174);r=rng.uniform(.007,.03)
        ball('Burbuja' if i%3 else 'Especia',(X[u,v],Y[u,v],Z[u,v]-.002),(r,r*.91,r*.38),m if i%3 else pepper,seg=8)
def escena():
    N=234
    sc,cam=setup(6,N,(.51,.482,.445))
    sc.render.film_transparent=True
    # El borde de atrás viene del plato. La salsa y los reflejos se ven
    # por debajo de los tres perfiles. El plano real se añade en une6.py.
    salsa(sc)
    espuma=mat('Plato de espuma',(.525,.512,.488),.47,**{'Specular IOR Level':.29})
    mist_noise(espuma,9,.047,.47)
    box('Apoyo',(0,6.04,1.69),(24,4.85,3.49),espuma,.18)
    box('Blanco',(0,0,-.14),(25,21,.28),espuma,.135)
    vapor(sc,(0,2.4,4.34),6.7,2.7,N,.094)
    area(sc,'Ventana',(-9,-12,16),(0,4,5),9,3050,(1,.96,.91))
    area(sc,'Reflejo de ventana',(4,10,13),(0,4,5),5.2,2710,(1,.82,.55))
    area(sc,'Tira blanca',(-6,10,9),(-3,4,5),4.1,1140,(1,.92,.78))
    area(sc,'Tarjeta',(7,-7,8),(4,5,6),5,660,(.86,.93,1))
    area(sc,'Ojos',(-2,-6,8),(0,5,6),4,415,(1,.97,.86))
    grande=actor(sc,6,eye=1.13)
    chico=actor(sc,4,scale=.71,eye=1.14)
    rex=actor(sc,1,eye=1.12)
    for f in range(1,N+1):
        rack=ramp(f,134,172)
        sube=ramp(f,1,49)
        sale=ramp(f,131,181)
        aim=6.50+.48*sube+16.45*sale
        p=(.1-.28*ramp(f,1,128),-14.8+1.20*ramp(f,1,129),12.79+.36*sube)
        adelanta=ramp(f,113,136)
        look(cam,p,(0,4.9,aim),16.05+.32*rack,.40/(1+24*adelanta),
             (0,1.9+3.14*ramp(f,1,46)+53*adelanta,5.6+4.9*rack),f)
        cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
        # El más pequeño se asoma desde el lomo del que abre la marcha.
        a=ramp(f,12,49);back=ramp(f,141,195)
        x=-3.83+.13*a-.18*back;y=5.14
        h=.08*sin(f*.102)
        pose(grande,f,x,y,-8-4*a+19*back,base=3.435,
             neck=-6+14*a-4*back,head=-5+4*a+2*back-3*pulse(f,110,12),
             turn=-5+6*back,eye=blink(f,72,148),tail=-8*a+4*sin(f*.11))
        b=ramp(f,33,63);peek=ramp(f,150,210)
        # Al girar, llevar los apoyos del pequeño en el marco del lomo.
        giro=rad(19*back)
        pose(chico,f,x-.824*cos(giro)-.15*sin(giro),y-.824*sin(giro)+.15*cos(giro),
             -8-7*b+19*back,base=6.245,pitch=11,
             neck=13-22*b-4*peek+2*sin(f*.13),head=-3-8*b+10*pulse(f,84,14),
             eye=blink(f,91,143),turn=-8+20*peek,tail=5+10*pulse(f,59,15)+h*15)
        hop=jump(f,48,69)+jump(f,82,109)+jump(f,118,143)
        squat=pulse(f,45,6)+pulse(f,79,7)+pulse(f,115,7)+pulse(f,146,6)
        b=ramp(f,152,210)
        pose(rex,f,3.99-.26*hop,5.26,187+3*hop-25*b,z=hop*1.63,base=3.435,
             pitch=-2-3*squat+5*hop,neck=-3-4*hop+21*b,head=-4*hop+7*b,
             turn=4-25*b,eye=blink(f,72,148,218),step=hop*12,tail=-14*hop+6*squat,encoge=.12*squat)
    finish(sc,6)
if __name__=='__main__':escena()
