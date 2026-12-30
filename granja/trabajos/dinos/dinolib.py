import bpy,numpy as np,json,math,os
from mathutils import Matrix,Vector,Quaternion,Euler
W=os.path.dirname(os.path.abspath(__file__))+'/'
Z={**np.load(W+'mallas.npz'),**np.load(W+'mallasH.npz')};META=json.load(open(W+'tex/meta.json'));T=.62
GAN=(.88,.84,.45)
pz=np.load(W+'poseA.npz');mk=np.load(W+'marco3.npz');B=mk['B'];O=mk['O'];U=float(mk['u'])
FL=np.array([0.,.0905,-1.21])
Gm=.01
def P(p,i=1):
    x0m,y1m=(-2.6,8.2) if i<5 else (-5.4,4.8)
    return np.array([x0m+p[0]*Gm,y1m-p[1]*Gm])
SPEC={
1:dict(nombre='rex',dn=(.905,.424),fw=(.424,-.905),
  huesos=dict(cuerpo=((330,900),(335,1060),.95),cuello=((335,1060),(352,1190),.75),cabeza=((352,1190),(390,1350),.8),cola1=((330,900),(220,800),.75),cola2=((220,800),(100,670),.7),pataA=((400,830),(505,715),.55),pataB=((450,925),(610,942),.6),brazo=((440,1060),(505,1105),.4)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',cola2='cola1',pataA='cuerpo',pataB='cuerpo',brazo='cuerpo'),ojo=(372,1262),rojo=.17),
2:dict(nombre='trice',dn=(0,-1),fw=(1,0),
  huesos=dict(cuerpo=((560,570),(780,540),1.15),cuello=((780,540),(880,505),.7),cabeza=((880,505),(1030,490),.8),cola1=((560,570),(405,500),.7),pataA=((560,690),(560,800),.55),pataB=((715,690),(712,800),.55)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo'),ojo=(955,458),rojo=.16),
3:dict(nombre='estego',dn=(.707,-.707),fw=(-.707,-.707),
  huesos=dict(cuerpo=((960,860),(840,960),1.1),cuello=((840,960),(730,1020),.8),cabeza=((730,1020),(570,1120),.8),cola1=((960,860),(1110,815),.6),pataA=((1010,920),(1120,935),.5),pataB=((895,1000),(945,1098),.55),brazo=((790,1050),(790,1135),.5),placa=((940,740),(965,600),.65)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo',brazo='cuello',placa='cuerpo'),ojo=(645,1062),rojo=.16),
4:dict(nombre='chico',dn=(0,-1),fw=(-1,0),
  huesos=dict(cuerpo=((650,290),(500,280),.95),cuello=((500,280),(400,230),.65),cabeza=((400,230),(245,185),.75),cola1=((650,290),(815,205),.65),pataA=((665,330),(668,428),.5),pataB=((455,330),(452,428),.5)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo'),ojo=(318,178),rojo=.15),
5:dict(nombre='estego2',dn=(.47,-.883),fw=(-.883,-.47),
  huesos=dict(cuerpo=((470,780),(330,830),1.1),cuello=((330,830),(240,900),.8),cabeza=((240,900),(125,965),.85),cola1=((470,780),(650,730),.8),pataA=((450,860),(480,935),.5),pataB=((320,930),(335,1010),.5)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo'),ojo=(188,900),rojo=.165),
6:dict(nombre='trice2',dn=(.438,-.899),fw=(.899,.438),
  huesos=dict(cuerpo=((760,500),(900,430),1.05),cuello=((900,430),(985,370),.8),cabeza=((985,370),(1110,320),.85),cola1=((760,500),(590,650),.8),pataA=((800,570),(812,650),.5),pataB=((950,490),(975,572),.5),cuerno=((930,270),(940,105),.6)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo',cuerno='cuello'),ojo=(1052,322),rojo=.165)}
def marcos():
    for i,s in SPEC.items():
        dn=np.array(s['dn'],float);dn/=np.linalg.norm(dn);fw=np.array(s['fw'],float);fw/=np.linalg.norm(fw)
        V=Z[f'v{i}'].astype(float);gd=np.percentile(V[:,:2]@dn,99.9)
        fA,fB=P(s['huesos']['pataA'][1],i),P(s['huesos']['pataB'][1],i);c=((fA+fB)/2)@fw
        p0=fw*c+dn*gd                       # punto del suelo entre las patas, en cm del plato
        up=np.r_[-dn,0];f3=np.r_[fw,0];lat=np.cross(up,f3)
        s['R']=np.c_[f3,lat,up];s['p0']=np.r_[p0,0]
marcos()
def img(path,cs='sRGB'):
    im=bpy.data.images.load(path,check_existing=True);im.colorspace_settings.name=cs;return im
def mat_nugget(i,gan=1.0,frio=False):
    m=bpy.data.materials.new(f'nugget{i}');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links
    b=N['Principled BSDF'];n=lambda t,**k:(lambda x:[setattr(x,a,v) for a,v in k.items()] and x or x)(N.new(t))
    at=n('ShaderNodeAttribute',attribute_name='reposo');nr=n('ShaderNodeAttribute',attribute_name='nreposo')
    x0,y1,w,h=META[f'n{i}']
    mp=n('ShaderNodeMapping');mp.inputs['Location'].default_value=(-x0/w,-(y1-h)/h,0);mp.inputs['Scale'].default_value=(1/w,1/h,1)
    L.new(at.outputs['Vector'],mp.inputs['Vector']);t=n('ShaderNodeTexImage',image=img(W+f'tex/n{i}.png'),extension='EXTEND',interpolation='Cubic');L.new(mp.outputs[0],t.inputs[0])
    c=img(W+'tex/costra.png');s=1/6.96
    sp=n('ShaderNodeSeparateXYZ');L.new(at.outputs['Vector'],sp.inputs[0])
    def lado(a,bb,off):
        cb=n('ShaderNodeCombineXYZ');L.new(sp.outputs[a],cb.inputs[0]);L.new(sp.outputs[bb],cb.inputs[1])
        q=n('ShaderNodeMapping');q.inputs['Location'].default_value=(off,off*.7,0);q.inputs['Scale'].default_value=(s,s,s);L.new(cb.outputs[0],q.inputs['Vector'])
        k=n('ShaderNodeTexImage',image=c,interpolation='Cubic');L.new(q.outputs[0],k.inputs[0]);return k
    kx=lado(1,2,.13*i);ky=lado(0,2,.29*i)
    sn=n('ShaderNodeSeparateXYZ');L.new(nr.outputs['Vector'],sn.inputs[0])
    def mr(sock,a,bb,ab=True):
        v=n('ShaderNodeMath',operation='ABSOLUTE');L.new(sock,v.inputs[0]);r=n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');r.inputs['From Min'].default_value=a;r.inputs['From Max'].default_value=bb;L.new(v.outputs[0],r.inputs['Value']);return r.outputs['Result']
    def mix(f,A,Bb):
        x=n('ShaderNodeMix',data_type='RGBA');L.new(f,x.inputs[0]);L.new(A,x.inputs[6]);L.new(Bb,x.inputs[7]);return x.outputs[2]
    side=mix(mr(sn.outputs[0],.4,.9),ky.outputs[0],kx.outputs[0]);col=mix(mr(sn.outputs[2],.18,.5),side,t.outputs[0])
    hs=n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');hs.inputs[0].default_value=1;hs.clamp_result=False;L.new(col,hs.inputs[6]);hs.inputs[7].default_value=(*[c*gan for c in GAN],1);out=hs.outputs[2]
    # relieve: alta frecuencia de la propia foto + ruido
    bw=n('ShaderNodeRGBToBW');L.new(col,bw.inputs[0])
    nz=n('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=5.5;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.62;L.new(at.outputs['Vector'],nz.inputs['Vector'])
    ad=n('ShaderNodeMath',operation='MULTIPLY_ADD');L.new(bw.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=2.2;L.new(nz.outputs[0],ad.inputs[2])
    bp=n('ShaderNodeBump');bp.inputs['Strength'].default_value=.8;bp.inputs['Distance'].default_value=.10;L.new(ad.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    if frio:
        vz=n('ShaderNodeTexNoise');vz.inputs['Scale'].default_value=1.3;vz.inputs['Detail'].default_value=8;vz.inputs['Roughness'].default_value=.7;L.new(at.outputs['Vector'],vz.inputs['Vector'])
        r=n('ShaderNodeMapRange');r.inputs['From Min'].default_value=.38;r.inputs['From Max'].default_value=.68;r.inputs['To Max'].default_value=.85;L.new(vz.outputs[0],r.inputs['Value'])
        x=n('ShaderNodeMix',data_type='RGBA');x.name='escarcha';L.new(r.outputs[0],x.inputs[0]);L.new(out,x.inputs[6]);x.inputs[7].default_value=(.80,.88,.95,1);out=x.outputs[2]
    L.new(out,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.58;b.inputs['Specular IOR Level'].default_value=.16
    b.inputs['Subsurface Weight'].default_value=.06;b.inputs['Subsurface Radius'].default_value=(.2,.12,.03);b.inputs['Subsurface Scale'].default_value=.6
    return m
def mat(n,c,r=.5,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    for a,v in k.items(): b.inputs[a].default_value=v
    return m
def dino(i,sc,nombre=None,frio=False,ojos=True):
    s=SPEC[i];nm=nombre or s['nombre'];V=Z[f'v{i}'].astype(float);F=Z[f'f{i}']
    loc=(V-s['p0'])@s['R']
    me=bpy.data.meshes.new(nm);me.vertices.add(len(V));me.vertices.foreach_set('co',loc.astype(np.float32).ravel())
    me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32));me.update(calc_edges=True);me.validate()
    # orientar normales hacia afuera
    vol=np.einsum('ij,ij->i',loc[F[:,0]],np.cross(loc[F[:,1]],loc[F[:,2]])).sum()
    if vol<0: me.flip_normals()
    me.shade_smooth()
    nn=np.empty(len(V)*3,np.float32);me.vertices.foreach_get('normal',nn);nn=nn.reshape(-1,3)@s['R'].T
    a=me.attributes.new('reposo','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',V.astype(np.float32).ravel())
    a=me.attributes.new('nreposo','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',nn.astype(np.float32).ravel())
    ob=bpy.data.objects.new(nm+'_malla',me);sc.collection.objects.link(ob);me.materials.append(mat_nugget(i,frio=frio))
    ar=bpy.data.armatures.new(nm);ao=bpy.data.objects.new(nm,ar);sc.collection.objects.link(ao)
    bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
    def l3(p): q=(np.r_[P(p,i),0]-s['p0'])@s['R'];return Vector((q[0],0,q[2]))
    eb={}
    for h,(a_,b_,_) in s['huesos'].items():
        e=ar.edit_bones.new(h);e.head=l3(a_);e.tail=l3(b_);e.align_roll(Vector((0,1,0)));eb[h]=e   # eje Z del hueso = lateral
    for h,p_ in s['padre'].items(): eb[h].parent=eb[p_]
    bpy.ops.object.mode_set(mode='OBJECT')
    # pesos
    q=V[:,:2];wt=[]
    for h,(a_,b_,sg) in s['huesos'].items():
        A,Bb=P(a_,i),P(b_,i);d=Bb-A;t=np.clip(((q-A)@d)/(d@d),0,1);D=np.linalg.norm(q-(A+t[:,None]*d),axis=1);wt.append(np.exp(-(D/(sg*.62))**2)+1e-9)
    wt=np.array(wt)**1.5;wt/=wt.sum(0)
    for k,h in enumerate(s['huesos']):
        g=ob.vertex_groups.new(name=h);w=np.round(wt[k],2)
        for val in np.unique(w):
            if val>0: g.add(np.where(w==val)[0].tolist(),float(val),'REPLACE')
    md=ob.modifiers.new('A','ARMATURE');md.object=ao;ob.parent=ao
    d=dict(i=i,ob=ob,ar=ao,s=s,ojos=[])
    if ojos:
        negro=bpy.data.materials.get('ojo') or mat('ojo',(.006,.005,.005),.07,**{'Specular IOR Level':.22})
        blanco=bpy.data.materials.get('ojob') or mat('ojob',(.86,.82,.74),.25,**{'Coat Weight':.4})
        parp=mat_nugget(i,frio=frio);r=s['rojo']*1.15;p=P(s['ojo'],i);near=np.hypot(*(q-p).T)<.12
        for sg in (1,-1):
            zz=V[near,2];z0=zz.max() if sg>0 else zz.min()
            c=(np.r_[p,z0-sg*r*.25]-s['p0'])@s['R']
            for nme,rad,mt in (('ojo',r,negro),):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=rad,location=c);o=bpy.context.object;o.name=f'{nm}_{nme}{sg}';o.data.shade_smooth();o.data.materials.append(mt)
                o.parent=ao;o.parent_type='BONE';o.parent_bone='cabeza';o.matrix_world=Matrix.Translation(c)
            # parpado: media esfera con costra
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=r*1.13,location=c);o=bpy.context.object;o.name=f'{nm}_parpado{sg}';me2=o.data
            import bmesh
            bm=bmesh.new();bm.from_mesh(me2);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.001],context='VERTS');bm.to_mesh(me2);bm.free();me2.shade_smooth()
            vv=np.array([v.co for v in me2.vertices]);base=np.r_[p,z0];a=me2.attributes.new('reposo','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',(vv*.8+base).astype(np.float32).ravel());a=me2.attributes.new('nreposo','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.tile(np.float32([0,0,1]),(len(vv),1)).ravel())
            o.modifiers.new('S','SOLIDIFY').thickness=.03;me2.materials.append(parp)
            o.parent=ao;o.parent_type='BONE';o.parent_bone='cabeza';o.matrix_world=Matrix.Translation(c);o['fuera']=1.0 if c[1]>0 else -1.0;d['ojos'].append((o,sg,o.matrix_basis.copy()))
    # matriz acostado (donde esta de verdad en el plato)
    R=Matrix(s['R'].tolist()).to_4x4();pp=s['p0'];d['acostado']=Matrix.Translation((pp[0],pp[1],T))@R
    ao.rotation_mode='QUATERNION';ao.matrix_basis=d['acostado']
    for pb in ao.pose.bones: pb.rotation_mode='XYZ'
    return d
def parpado(d,ab,f=None):
    # 1 abierto, 0 cerrado
    for o,sg,mb in d['ojos']:
        a=math.radians(-90+ab*140)*o['fuera']
        o.rotation_mode='XYZ';o.matrix_basis=mb@Matrix.Rotation(a,4,'X')
        if f is not None: o.keyframe_insert('rotation_euler',frame=f)
def camara_real(sc,cam,n,pz=pz,B=B,O=O,U=U,parent=None):
    M=pz['M'][n];R=M[:,:3]@B;t=(M[:,:3]@O+M[:,3])*U
    C=-R.T@t;Rb=R.T@np.diag([1,-1,-1]);m=np.eye(4);m[:3,:3]=Rb;m[:3,3]=C;return Matrix(m.tolist())
def lente(cam,sc,K=pz['K'],w=1080,h=1920):
    cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;cam.data.lens=K[0,0]/h*24;cam.data.clip_start=.05;cam.data.clip_end=5000
def suelo(padre='plato',sc=None):
    e=bpy.data.objects.new(padre,None);sc.collection.objects.link(e);n=Vector((-FL[0],-FL[1],1)).normalized();ex=Vector((1,0,FL[0]));ex=(ex-ex.dot(n)*n).normalized();ey=n.cross(ex)
    e.matrix_world=Matrix.Translation((0,0,FL[2]))@Matrix(((ex.x,ey.x,n.x),(ex.y,ey.y,n.y),(ex.z,ey.z,n.z))).to_4x4();return e
def motor(sc,muestras=32,w=1080,h=1920,res=100):
    r=sc.render;r.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=muestras;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=8;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False;sc.cycles.sample_clamp_indirect=4
    r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=res;r.fps=60;sc.view_settings.view_transform='Standard';r.image_settings.file_format='PNG'
def area(sc,nm,loc,mira,tam,w,col=(1,1,1)):
    l=bpy.data.lights.new(nm,'AREA');l.size=tam;l.energy=w;l.color=col;o=bpy.data.objects.new(nm,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(mira)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
