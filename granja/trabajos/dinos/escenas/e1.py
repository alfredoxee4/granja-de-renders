"""H. El primer sobresalto. También utilidades compartidas de rodaje."""
import sys,os,math,time,random
from pathlib import Path
from math import sin,cos,pi,radians as rad,degrees,atan2,sqrt,exp
import numpy as np
import bpy
from mathutils import Matrix,Vector,Euler,Quaternion
S=Path(__file__).resolve().parent
D=S.parent
T=D.parents[3]/'trabajo3d'
sys.path[:0]=[str(S),str(D)]
import dinolib as dl
from dinolib import area,mat
def sat(t): return min(1,max(t,0))
def sm(t):
    a=sat(t)
    return a*a*(3-2*a)
def ramp(f,a,b): return sm((f-a)/(b-a))
def k(f,*pairs):
    for (a,x),(b,y) in zip(pairs,pairs[1:]):
        if f<b:return x+(y-x)*ramp(f,a,b)
    return pairs[-1][1]
def pulse(f,c,d): return sm(1-abs(f-c)/d)
def jump(f,a,b):
    t=sat((f-a)/(b-a))
    return 4*t*(1-t)
def blink(f,*centers):return 1-max([pulse(f,c,4) for c in centers]+[0])
def key(ob,prop,f,v):
    setattr(ob,prop,v)
    ob.keyframe_insert(data_path=prop,frame=f)
    return ob
def at(o,f,xyz):return key(o,'location',f,xyz)
def empty(sc,name,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);o.location=loc
    return o
def put(o,material=None,parent=None):
    if material:o.data.materials.append(material)
    if parent:o.parent=parent
    return o
def box(name,loc,size,m,bevel=0,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=name;o.data.transform(Matrix.Diagonal((*size,1)))
    if bevel:
        b=o.modifiers.new('Cantos','BEVEL');b.width=bevel;b.segments=5
        o.modifiers.new('Normales','WEIGHTED_NORMAL')
    return put(o,m,parent)
def ball(name,loc,r,m,parent=None,seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=max(8,seg//2),radius=1,location=loc)
    o=bpy.context.object;o.name=name;o.scale=r if isinstance(r,(tuple,list)) else (r,r,r);o.data.shade_smooth()
    return put(o,m,parent)
def mesh(sc,name,points,faces,m=None,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata(points,[],faces);me.update()
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    return put(o,m,parent)
def mist_noise(m,scale,depth,amount=.38):
    nt=m.node_tree;n=nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'],n.inputs[0])
    b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=amount;b.inputs['Distance'].default_value=depth
    nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    return n
elenco=[]
def setup(n,count,amb=(.42,.4,.37)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.name='Dinos E%d'%n
    sc.world=bpy.data.worlds.new('Ambiente');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(*amb,1)
    dl.motor(sc);sc.frame_start=1;sc.frame_end=count;sc.render.fps_base=1
    sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.5;sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.color_depth='16';sc.render.filepath='//e%d/'%n
    cam=bpy.data.objects.new('Macro',bpy.data.cameras.new('Lente'));sc.collection.objects.link(cam);sc.camera=cam
    cam.data.clip_start=.025;cam.data.clip_end=5000
    cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24
    bpy.context.preferences.filepaths.save_version=0
    return sc,cam
def look(cam,p,target,lens=35,fstop=0,focus=None,f=None):
    cam.location=p;v=Vector(target)-Vector(p)
    cam.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    if fstop:
        df=cam.data.dof;df.use_dof=True;df.aperture_fstop=fstop
        df.focus_distance=(Vector(focus)-Vector(p)).dot(v.normalized()) if focus is not None else v.length
        if f:df.keyframe_insert('focus_distance',frame=f)
    if f:
        cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.keyframe_insert('lens',frame=f)
def finish(sc,n):
    if os.environ.get('DINOS_REVISION') and elenco:
        salida=os.environ['DINOS_REVISION']
        sys.path.insert(0,str(Path(salida).parent))
        from comprueba import revisa
        revisa(n,elenco,sc.camera,sc,salida)
    sc.frame_set(1);bpy.ops.file.pack_all()
    assert len(bpy.data.scenes)==1
    assert all(im.packed_file or im.source!='FILE' for im in bpy.data.images)
    dst=D/'blend'/('e%d.blend'%n)
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
    assert dst.stat().st_size<90000000
    print('Empacado',dst,dst.stat().st_size,flush=True)

def actor(sc,i,parent=None,cold=False,scale=1,eye=1.12):
    d=dl.dino(i,sc,frio=cold,real=parent is not None)
    ar=d['ar'];ar.parent=parent
    d.update(size=scale,radio=eye)
    if os.environ.get("DINOS_REVISION"):elenco.append(d)
    # Puntos de control de la piel. Los apoyos y las órbitas se evalúan
    # durante el armado, sin simulaciones ni scripts en la granja.
    me=d['ob'].data;vv=me.vertices
    idx=np.arange(0,len(vv),6)
    pts=np.asarray([(*vv[int(j)].co,1) for j in idx],np.float32)
    weights=np.zeros((len(idx),len(ar.pose.bones)),np.float32)
    for row,j in enumerate(idx):
        for g in vv[int(j)].groups:weights[row,g.group]=g.weight
    weights/=weights.sum(axis=1,keepdims=True).clip(.00001)
    d['support']=[]
    for gi,group in enumerate(d['ob'].vertex_groups):
        b=ar.pose.bones[group.name];a=b.bone.matrix_local.copy()
        js=np.where(weights[:,gi]>0)[0]
        d['support'].append((group.name,b.parent.name if b.parent else '',a,b.parent.bone.matrix_local.inverted()@a if b.parent else a,a.inverted(),js,pts[js]*weights[js,gi,None]))
    d['len']=len(idx)
    return d

def pose(d,f,x,y,yaw,roll=0,pitch=0,z=0,neck=0,head=0,turn=0,tail=0,step=0,eye=1,flat=0,exact=False,body=0,base=0,lean=0,one=0,extra=None,brota=None,encoge=0,escala=1.,aire=0.,curva=0.,apoyo=0.):
    ar=d['ar'];prev=ar.rotation_quaternion.copy()
    q=Euler((rad(roll),-rad(pitch),rad(yaw))).to_quaternion()
    if flat:q=q.slerp(d['acostado'].to_quaternion(),flat)
    if exact:q=d['acostado'].to_quaternion()
    if q.dot(prev)<0:q.negate()
    a=(1-flat if brota is None else brota) if not exact else 0.
    t=ramp(a,.56,1) if d['reposo'] else 1.
    largo=d['i']==4
    ang={'cuerpo':(0,0,-body),
         'cuello':(.30*turn,lean,-neck*(.63 if largo else 1)),
         'arco':(.12*turn,0,-neck*.26),'nuca':(.1*turn,0,-neck*.11),
         'cabeza':((.48 if largo else .70)*turn,0,-head),
         'cola1':(curva*.31,0,tail*.48),'cola2':(curva*.36,0,tail*.44),'cola3':(curva*.33,0,tail*.32),
         'pataA':(0,0,-step),'pataB':(0,0,step),'pataC':(0,0,step),'pataD':(0,0,-step),
         'brazo-1':(0,0,step*.47),'brazo1':(0,0,-step*.47)}
    if apoyo:
        for h in ('pataA','pataB','pataC','pataD'):
            ang[h]=(0,-roll*.78*apoyo,ang[h][2])
    if extra:ang.update(extra)
    mats={};pts=np.zeros((d['len'],3),'f')
    st,sp=dl.volumen(a)
    c=d['centro']
    for name,parent,rest,rel,inv,idx,wp in d['support']:
        b=ar.pose.bones[name]
        key(b,'rotation_euler',f,tuple(rad(v*t) for v in ang.get(name,(0,0,0))))
        if name.startswith('pata'):
            # Levantar alternadamente las dos diagonales cuando avanzan.
            pie=1 if name in ('pataA','pataD') else -1
            # Equilibrar ambos lados al inclinar el lomo hacia la cámara.
            # Conservar la oscilación vertical de las patas en marcha.
            pos=b.bone.head_local
            delta=apoyo*(pos.y*sin(rad(roll))+pos.x*sin(rad(pitch)))/pos.z
            key(b,'scale',f,(1+t*(delta-encoge-max(0,aire*pie)),1,1))
        m=(mats[parent]@rel if parent else rest)@b.matrix_basis;mats[name]=m
        mat_=np.array(m@inv,dtype='f',copy=True)[:3]
        if st<1.:
            mat_[:,3]+=mat_[:,:3]@c*(1-st);mat_[:,:3]*=st
        pts[idx]+=wp@mat_.T
    dl.despertar(d,a,f)
    size=(d['size']*escala)*(1-flat)+flat
    v=pts@np.asarray(q.to_matrix(),dtype='f').T
    low=v[:,2].min()
    nube=None
    if d['reposo'] and a<.95:
        nube=(d['loc'][::10]*sp+c*(1-sp))@np.array(q.to_matrix()).T
        low=min(low,nube[:,2].min())
    xy=np.array([x,y])
    if flat:
        dest=d['acostado'].translation
        # Interpolar el núcleo del cuerpo, evitando que gire alrededor de los pies.
        q0=np.array(d['acostado'].to_3x3())@c;qt=np.array(q.to_matrix())@c
        q1=np.array(Euler((rad(roll),-rad(pitch),rad(yaw))).to_matrix())@c
        xy=(xy+q1[:2]*size)*(1-flat)+(np.array(dest[:2])+q0[:2])*flat-qt[:2]*size
    altura=(-float(low)+.006)*size
    if flat:altura+=(dl.T-altura)*flat**6
    xyz=(*xy,base+z+altura)
    if exact:xyz=d['acostado'].translation
    at(ar,f,xyz);key(ar,'rotation_quaternion',f,q);key(ar,'scale',f,(size,)*3)
    dl.parpado(d,eye,f,a,one)
    if os.environ.get('DINOS_REVISION'):
        p=v[::5]*size+xyz
        if nube is not None:p=np.vstack([p,nube[::7]*size+xyz])
        ojos=[]
        for o,sg,mb in d['ojos']:
            local=mb.translation+Vector((0,ar.data.bones['cabeza'].length,0))
            ojos.append(tuple((q@(mats['cabeza']@local))*size+Vector(xyz)))
        d.setdefault('revision',[]).append((f,p,ojos,a))
    return Vector(xyz)

def real(n,count,start):
    import geo,geoH
    g=geoH if n==1 else geo
    sc,cam=setup(n,count,(.48,.45,.42));sc.render.film_transparent=True
    dl.FL=g.co;floor=dl.suelo(sc=sc);dl.lente(cam,sc,g.K)
    cam.rotation_mode='QUATERNION'
    for f in range(1,count+1):
        q=cam.rotation_quaternion.copy()
        m=dl.camara_real(sc,cam,start+f-1,g.z,g.B,g.O,g.u)
        ori=m.to_quaternion()
        if ori.dot(q)<0: ori.negate()
        at(cam,f,m.translation);key(cam,'rotation_quaternion',f,ori)
    bpy.ops.mesh.primitive_circle_add(vertices=96,radius=11.3,fill_type='NGON',location=(0,0,-.008))
    o=bpy.context.object;o.name='Foam | sombras';o.parent=floor;o.is_shadow_catcher=True
    put(o,mat('Rebote blanco',(.86,.82,.76)))
    area(sc,'Techo',(13,-5,32),(0,0,0),13,6200,(1,.93,.82))
    area(sc,'Ventana',(-14,-16,14),(0,0,1),18,2600,(1,.97,.93))
    area(sc,'Brillo',(1,11,19),(1,0,1),7,1550,(1,.9,.76))
    return sc,floor
def escena():
    sc,floor=real(1,190,78)
    for i in (5,6):
        d=actor(sc,i,floor,eye=1.12);left=i==5
        for f in range(1,191):
            n=f+77;t=n-(5 if left else 0)
            up=ramp(t,104,122);vivo=ramp(t,107,119)
            run=ramp(n,234,248);dash=sat((n-239)/25)**1.47
            phase=(n-233)*.61+(pi if left else 0)
            gait=sin(phase)*run
            if left:
                x=k(n,(123,.9),(164,.79),(200,.47),(213,.12),(227,-2.35),(233,-2.01),(238,-2.37))+12.9*dash
                y=k(n,(122,-1.26),(158,-.23),(186,.11),(215,-2.93),(232,-2.27),(236,-2.23),(245,-5.14))
                yaw=k(n,(122,4),(159,6),(195,2),(218,5),(232,19),(237,19),(248,-4),(267,4))
            else:
                x=k(n,(122,6.55),(177,7.04),(203,4.88),(215,3.79),(227,5.43),(233,5.12),(238,5.40))-13.9*dash
                y=k(n,(122,2.95),(166,4.53),(192,4.13),(214,2.46),(230,-.75),(237,-.74),(246,-1.01))
                yaw=k(n,(122,186),(163,188),(198,183),(213,188),(231,199),(237,199),(247,185),(267,181))
            look_up=k(t,(115,0),(126,12),(169,13),(183,19),(204,8),(231,5),(237,-6),(244,9),(253,3))
            look_up+=(11 if left else -10)*pulse(n,233,18)
            side=-cos(rad(yaw))*k(n,(114,25),(144,31),(184,32),(218,30),(232,26),(246,25),(260,34))
            spring=.90*jump(t,104,125)+.125*jump(t,126,133)+.28*jump(n,236,245)
            pose(d,f,x,y,yaw,roll=side+gait*5,pitch=up*(1+2*cos(phase)*run),
                 z=spring+.12*run*gait*gait,apoyo=.98,neck=look_up,head=look_up*.35-5*gait,
                 turn=(1 if left else -1)*(pulse(n,191,19)*11-6*gait),
                 tail=up*(5+gait*17-10*pulse(t,124,8)),step=24*gait+12*jump(t,104,125),
                 aire=.15*run*cos(phase),escala=1+.044*pulse(t,119,6)-.034*pulse(t,125,4),
                 eye=ramp(t,87,94)*blink(t,112,129,222 if left else 181),flat=1-up,brota=vivo,exact=t<87)
    finish(sc,1)
if __name__=='__main__':escena()
