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
    sc.frame_set(1);bpy.ops.file.pack_all()
    assert len(bpy.data.scenes)==1
    assert all(im.packed_file or im.source!='FILE' for im in bpy.data.images)
    dst=D/'blend'/('e%d.blend'%n)
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
    assert dst.stat().st_size<90000000
    print('Empacado',dst,dst.stat().st_size,flush=True)
    if '--prueba' not in sys.argv:return
    out=T/('e%d'%n);out.mkdir(exist_ok=True)
    frames=sys.argv[sys.argv.index('--prueba')+1:]
    sc.render.resolution_percentage=25;sc.cycles.samples=8;sc.cycles.max_bounces=3
    sc.render.image_settings.color_depth='8';sc.render.use_persistent_data=True
    sc.cycles.denoising_use_gpu=False
    if sys.platform=='darwin':
        cp=bpy.context.preferences.addons['cycles'].preferences
        cp.compute_device_type='METAL';cp.get_devices()
        for dev in cp.devices:dev.use=dev.type=='METAL'
        if any(dev.use for dev in cp.devices):sc.cycles.device='GPU'
    sc.render.threads_mode='FIXED';sc.render.threads=4
    start=time.monotonic()
    for f in map(int,frames):
        if time.monotonic()-start>420: print('Tanda terminada',flush=True);break
        sc.frame_set(f);sc.render.filepath=str(out/('%04d.png'%f))
        bpy.ops.render.render(write_still=True)
        print('Cuadro',f,round(time.monotonic()-start,2),flush=True)
def actor(sc,i,parent=None,cold=False,scale=1,eye=1.12):
    d=dl.dino(i,sc,frio=cold);ar=d['ar'];ar.parent=parent
    for o in ar.children:
        if '_ojo' in o.name:o.scale=(eye,)*3
    d['ojos']=[(o,sg,mb@Matrix.Diagonal((eye,eye,eye,1))) for o,sg,mb in d['ojos']]
    d['size']=scale
    # Subconjunto de la piel, en reposo, con los mismos grupos y pesos que la malla.
    me=d['ob'].data;vv=me.vertices;idx=np.arange(0,len(vv),11)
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
def pose(d,f,x,y,yaw,roll=0,pitch=0,z=0,neck=0,head=0,turn=0,tail=0,step=0,eye=1,flat=0,exact=False,body=0,base=0,lean=0,one=False,extra=None):
    ar=d['ar'];prev=ar.rotation_quaternion.copy()
    q=Euler((rad(roll),-rad(pitch),rad(yaw))).to_quaternion()
    if flat:q=q.slerp(d['acostado'].to_quaternion(),flat)
    if exact:q=d['acostado'].to_quaternion()
    if q.dot(prev)<0:q.negate()
    ang={'cuerpo':(0,0,-body),'cuello':(.55*turn,lean,-neck),'cabeza':(.45*turn,0,-head),
         'cola1':(0,0,tail),'cola2':(0,0,.45*tail),'pataA':(0,0,-step),'pataB':(0,0,step)}
    if extra:ang.update(extra)
    # Apoyar la piel deformada, incluso al girar de canto. El salto es independiente.
    mats={};h=np.zeros(d['len'],np.float32)
    for name,parent,rest,rel,inv,idx,wp in d['support']:
        b=ar.pose.bones[name]
        v=ang.get(name,(0,0,0)) if not exact else (0,0,0)
        key(b,'rotation_euler',f,tuple(rad(t) for t in v))
        m=(mats[parent]@rel if parent else rest)@b.matrix_basis;mats[name]=m
        axis=np.asarray((q.to_matrix().to_4x4()@m@inv)[2],np.float32)
        h[idx]+=np.sum(wp*axis,axis=1)
    size=d['size'];ar.scale=(size,)*3
    xyz=(x,y,base+z+(-float(h.min())+.009)*size)
    if flat:
        dest=d['acostado'].translation
        xyz=tuple(a*(1-flat)+b*flat for a,b in zip(xyz[:2],dest[:2]))+(xyz[2]+(.62-xyz[2])*flat**16,)
    if exact:xyz=d['acostado'].translation
    at(ar,f,xyz);key(ar,'rotation_quaternion',f,q)
    dl.parpado(d,eye*1.17,f)
    if one:
        for o,sg,mb in d['ojos']:
            if o['fuera']>0:
                o.matrix_basis=mb@Matrix.Rotation(-pi/2,4,'X');o.keyframe_insert('rotation_euler',frame=f)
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
        d=actor(sc,i,floor,eye=1.24);left=i==5
        for f in range(1,191):
            n=f+77;t=n-(5 if left else 0)
            up=ramp(t,104,122);run=ramp(n,234,248);dash=sat((n-244)/23)**1.4
            phase=(n-233)*.61+(pi if left else 0)
            gait=sin(phase)*run
            if left:
                x=k(n,(121,-2.65),(166,-2.96),(216,-2.47),(235,-2.12),(242,-3.03))-6.8*dash
                y=k(n,(119,-3.6),(175,-2.6),(228,-2.38),(250,-3.3))-1.85*dash
                yaw=k(n,(112,208),(153,150),(172,143),(203,10),(233,13),(249,-144),(267,-161))
            else:
                x=k(n,(121,3.63),(163,3.33),(218,3.91),(235,3.73),(243,3.95))+6.45*dash
                y=k(n,(121,.56),(175,.15),(235,-.65),(250,-2.66))-2.8*dash
                yaw=k(n,(110,26),(156,54),(169,54),(199,199),(234,198),(249,327),(267,340))
            look_up=k(t,(115,0),(126,16),(169,17),(183,25),(211,8),(231,7),(237,-8),(244,13),(253,1))
            side=(-1 if left else 1)*k(n,(115,0),(158,-17),(181,-19),(212,21),(236,23),(253,-11))
            spring=.84*jump(t,104,125)+.11*jump(t,126,133)+.22*jump(n,236,245)
            wag=sin((t-90)*.37)*pulse(t,93,7)*9
            pose(d,f,x,y,yaw,roll=side+gait*12,pitch=up*(3+3*cos(phase)*run),z=spring+.15*run*gait*gait,
                 neck=look_up,head=look_up*.42-5*gait,turn=(1 if left else -1)*(pulse(n,191,19)*24-10*gait),
                 tail=wag+up*(6+gait*16-11*pulse(t,124,8)),step=27*gait+12*jump(t,104,125),
                 eye=ramp(t,87,94)*blink(t,129,222 if left else 181),flat=1-up,exact=t<87)
    finish(sc,1)
if __name__=='__main__':escena()
