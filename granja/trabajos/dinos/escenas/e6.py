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
def fondo(sc,cam):
    # Una sola imagen empacada, 104 celdas. Foco suave al principio y A 445-544
    # consecutivos al final. No se sintetizan caras ni cuadros intermedios.
    import cv2 as cv
    cv.setNumThreads(1)
    w,h=432,768;cols=13;rows=8
    atlas=np.empty((rows*h,cols*w,3),np.uint8)
    for j,a in enumerate([418,423,432,439]+list(range(445,545))):
        im=cv.imread(str(T/'A'/('%05d.jpg'%a)))
        t=ramp(a,466,538)
        cx=int(523+58*t);y=int(261+110*t)
        # Encuadre uniforme de 9:16. La parte baja queda tapada por la salsa.
        crop=im[y:y+896,cx-252:cx+252]
        frame=cv.resize(crop,(w,h),interpolation=cv.INTER_AREA)
        sigma=27*(1-ramp(a,445,481))
        if sigma>.26:frame=cv.GaussianBlur(frame,(0,0),sigma)
        row,col=divmod(j,cols);atlas[row*h:(row+1)*h,col*w:(col+1)*w]=frame
    path=T/'avril.jpg';cv.imwrite(str(path),atlas,[cv.IMWRITE_JPEG_QUALITY,96]);del atlas
    m=bpy.data.materials.new('A | original');m.use_nodes=True
    nt=m.node_tree;N=nt.nodes;link=nt.links.new
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');link(tc.outputs['Window'],mp.inputs[0])
    mp.inputs[3].default_value=(.994/cols,.994/rows,1)
    for f in range(1,235):
        j=max(0,f-131) if f>=132 else min(3,(f-1)//34)
        row,col=divmod(j,cols)
        key(mp.inputs[1],'default_value',f,((col+.003)/cols,1-(row+.997)/rows,0))
    tex=N.new('ShaderNodeTexImage');tex.image=dl.img(str(path));link(mp.outputs[0],tex.inputs[0])
    e=N.new('ShaderNodeEmission');link(tex.outputs[0],e.inputs[0]);link(e.outputs[0],N['Material Output'].inputs[0])
    p=mesh(sc,'Avril | placa de fondo',[(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[(0,1,2,3)],m,cam)
    p.location.z=-66;p.visible_shadow=False;p.visible_diffuse=False;p.visible_glossy=False
def salsa(sc):
    porcelain=mat('Crema',(.83,.701,.52),.26,**{'Coat Weight':.24})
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
    ramp1.color_ramp.elements[0].color=(.47,.098,.028,1);ramp1.color_ramp.elements[1].color=(.85,.365,.142,1)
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
    sc,cam=setup(6,234,(.49,.426,.36))
    # El fondo (Avril) lo pone une6.py a toda resolución; aquí queda transparente
    sc.render.film_transparent=True;salsa(sc)
    box('Blanco',(0,0,-.1),(32,32,.2),mat('Plato',(.9,.84,.74),.5)).visible_camera=False
    vapor(sc,(0,2.9,3.94),6.9,2.05,234,.115)
    area(sc,'Softbox',(-4,-3,12),(0,1,3),6,430,(1,.93,.84))
    area(sc,'Reflejo de ventana',(3,7,8),(0,1,3),3.3,400,(1,.82,.6))
    area(sc,'Tira blanca',(-5,4,6.5),(0,0,3),2,120)
    group={i:actor(sc,i,scale={1:1,4:.67,6:1}[i],eye=1.25) for i in (6,4,1)}
    for f in range(1,235):
        rack=ramp(f,134,172)
        aim=k(f,(1,3.32),(39,4.13),(72,4.65),(126,4.7),(181,6.12),(234,6.25))
        p=(.21-.45*ramp(f,1,153),-3.25+.9*ramp(f,1,234),5.06+.66*ramp(f,1,74))
        look(cam,p,(0,3.4,aim),15.1+.8*rack,.145,(0,.45+4*ramp(f,1,47)+50*rack,4.18+2*rack),f)
        a=ramp(f,12,49);back=ramp(f,141,195)
        x=-3.48+.58*a-.24*back;y=5.96+.25*back
        h=21*a+1.8*pulse(f,48,8)
        pose(group[6],f,x,y,-24+48*back,roll=-7*a,pitch=h,neck=-24+43*a+12*back,turn=30*back,head=-5+6*a+5*back,
             eye=blink(f,72,148),tail=-12*a)
        b=ramp(f,34,63);peek=ramp(f,150,210)
        pose(group[4],f,x-.23,y+.1,-24+64*peek,pitch=-12+16*b,
             base=2.96+.45*a,neck=-24+35*b+11*peek,head=-9+8*b+8*pulse(f,84,14),
             eye=blink(f,91,143),turn=20*peek,tail=5+8*pulse(f,59,15))
        hop=jump(f,48,69)+jump(f,82,109)+jump(f,118,143)
        squat=pulse(f,45,6)+pulse(f,79,7)+pulse(f,115,7)+pulse(f,146,6)
        b=ramp(f,152,210)
        pose(group[1],f,4.47,5.93,202-48*b,z=hop*1.28,pitch=-12-5*squat+9*hop+15*b,neck=-7+13*hop+20*b,head=3*hop+9*b,
             turn=-24*b,eye=blink(f,72,148,218),step=hop*16,tail=-12*hop+6*squat)
    finish(sc,6)
if __name__=='__main__':escena()
