"""El congelador: la era de hielo. Lo usan E3 y E8."""
from e1 import *
RN=np.random.default_rng(11)
_P=[(RN.uniform(-1,1,2)*w,RN.uniform(0,6.28),a) for w,a,n in ((.09,.9,5),(.22,.34,6),(.6,.10,7)) for _ in range(n)]
PASO=None
MONT=[]                                   # montones: (x,y,radio,alto)
def H(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);z=sum(a*np.sin(w[0]*x+w[1]*y+p) for w,p,a in _P)*.42
    for mx,my,r,h in MONT:z=z+h*np.exp(-(((x-mx)**2+(y-my)**2)/r**2)**1.15)
    if PASO:
        x0,x1,y0,y1=PASO
        # La huella compactada queda plana. Los montículos se conservan
        # fuera de la zona donde pisan, con una transición sin escalones.
        u=np.clip(np.maximum(np.maximum(x0-x,x-x1),np.maximum(y0-y,y-y1))/6,0,1)
        z=z*u*u*(3-2*u)
    return z
def nieve():
    m=mat('Nieve',(.80,.89,1.),.62,**{'Specular IOR Level':.35,'Subsurface Weight':.22,'Subsurface Scale':.7});m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.35,.65,1.)
    mist_noise(m,9,.10,.55);return m
def piso(sc,m,x=(-34,34),y=(-30,62),p=.42):
    X=np.arange(x[0],x[1],p);Y=np.arange(y[0],y[1],p);A,B=np.meshgrid(X,Y);Z=H(A,B)+RN.normal(0,.018,A.shape);n=len(X)
    me=bpy.data.meshes.new('Nieve');q=(np.arange(len(Y)-1)[:,None]*n+np.arange(n-1)).ravel();F=np.c_[q,q+1,q+n+1,q+n]
    me.from_pydata(np.c_[A.ravel(),B.ravel(),Z.ravel()].tolist(),[],F.tolist());me.shade_smooth();o=bpy.data.objects.new('Nieve',me);sc.collection.objects.link(o);return put(o,m)
def bolsa(sc,loc,yaw=0,roll=0,tilt=8,w=23.):
    im=bpy.data.images.load(str(D/'tex/bolsa.jpg'));hh=w*im.size[1]/im.size[0];n=70;U,V=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n))
    e=np.minimum(1,np.minimum(U,1-U)/.16);t=np.minimum(1,(1-V)/.13);r=np.random.default_rng(3)
    b=3.1*np.sin(e*pi/2)**.8*np.sin(t*pi/2)**1.2+sum(a*np.sin(r.uniform(-k,k)*U+r.uniform(-k,k)*V+r.uniform(0,6)) for k,a,c in ((14,.16,5),(38,.05,8)) for _ in range(c))*np.clip(e+.2,0,1)
    P=np.c_[((U-.5)*w*(1-.03*np.sin(V*pi))).ravel(),-b.ravel(),(V*hh).ravel()];q=(np.arange(n-1)[:,None]*n+np.arange(n-1)).ravel()
    o=mesh(sc,'Bolsa Real Good Foods',P.tolist(),np.c_[q,q+1,q+n+1,q+n].tolist());me=o.data;me.shade_smooth();uv=me.uv_layers.new();L=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',L);uv.data.foreach_set('uv',np.c_[U.ravel(),V.ravel()][L].astype('f').ravel())
    m=mat('Plastico',(1,1,1),.33,**{'Specular IOR Level':.4,'Coat Weight':.25,'Coat Roughness':.18});nt=m.node_tree;N=nt.nodes;t=N.new('ShaderNodeTexImage');t.image=im;t.interpolation='Cubic';t.extension='EXTEND'
    ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=.55;ns.inputs['Detail'].default_value=9;ns.inputs['Roughness'].default_value=.72;co=N.new('ShaderNodeTexCoord');nt.links.new(co.outputs['Object'],ns.inputs[0])
    sp=N.new('ShaderNodeSeparateXYZ');nt.links.new(co.outputs['UV'],sp.inputs[0]);mr=N.new('ShaderNodeMath');mr.operation='MULTIPLY_ADD';nt.links.new(sp.outputs[1],mr.inputs[0]);mr.inputs[1].default_value=-.42;nt.links.new(ns.outputs[0],mr.inputs[2])
    rg=N.new('ShaderNodeMapRange');rg.inputs['From Min'].default_value=.33;rg.inputs['From Max'].default_value=.52;rg.inputs['To Max'].default_value=.86;nt.links.new(mr.outputs[0],rg.inputs[0])
    x=N.new('ShaderNodeMix');x.data_type='RGBA';nt.links.new(rg.outputs[0],x.inputs[0]);nt.links.new(t.outputs[0],x.inputs[6]);x.inputs[7].default_value=(.82,.90,.98,1);nt.links.new(x.outputs[2],N['Principled BSDF'].inputs['Base Color'])
    o.rotation_euler=(rad(-tilt),rad(roll),rad(yaw));o.location=loc;put(o,m);return o
def niebla(sc,y,z,op,col,vel,n,count,esc=.05,w=120,h=44,sube=0):
    m=bpy.data.materials.new('Niebla');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;N.clear();a=N.new('ShaderNodeOutputMaterial');mx=N.new('ShaderNodeMixShader');tr=N.new('ShaderNodeBsdfTransparent');em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(*col,1)
    ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=esc;ns.inputs['Detail'].default_value=4;mp=N.new('ShaderNodeMapping');co=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ')
    nt.links.new(co.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],ns.inputs[0]);r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.36;r.inputs['From Max'].default_value=.72;r.inputs['To Max'].default_value=op;nt.links.new(ns.outputs[0],r.inputs[0])
    nt.links.new(co.outputs['Object'],sp.inputs[0]);g=N.new('ShaderNodeMapRange');g.interpolation_type='SMOOTHSTEP';g.inputs['From Min'].default_value=h*.42;g.inputs['From Max'].default_value=-h*.3;nt.links.new(sp.outputs[1],g.inputs[0])
    k_=N.new('ShaderNodeMath');k_.operation='MULTIPLY';nt.links.new(r.outputs[0],k_.inputs[0]);nt.links.new(g.outputs[0],k_.inputs[1]);
    if sube:                              # vapor: se desvanece también abajo, para que no se vea dónde toca el piso
        g2=N.new('ShaderNodeMapRange');g2.interpolation_type='SMOOTHSTEP';g2.inputs['From Min'].default_value=-h*.36;g2.inputs['From Max'].default_value=-h*.05;nt.links.new(sp.outputs[1],g2.inputs[0]);k2=N.new('ShaderNodeMath');k2.operation='MULTIPLY';nt.links.new(k_.outputs[0],k2.inputs[0]);nt.links.new(g2.outputs[0],k2.inputs[1]);k_=k2
    nt.links.new(k_.outputs[0],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],a.inputs[0])
    for f in (1,count):mp.inputs['Location'].default_value=(n*9+vel*f/60,-sube*f/60,n*3+f*.004);mp.inputs['Location'].keyframe_insert('default_value',frame=f)
    lin(nt)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,y,z),rotation=(pi/2,0,0));o=bpy.context.object;o.name='Niebla';o.data.transform(Matrix.Diagonal((w,h,1,1)));o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;return put(o,m)
def curvas(i):
    a=i.animation_data.action
    return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves] if hasattr(a,'layers') else a.fcurves
def lin(i):
    for c in curvas(i):
        for q in c.keyframe_points:q.interpolation='LINEAR'
def copos(sc,n,count,caja,viento,r=(.035,.10),seed=1,ancla=None,nace=None):
    q=np.random.default_rng(seed);m=mat('Copo',(.93,.97,1.),.8,**{'Emission Color':(.75,.87,1,1),'Emission Strength':.35});bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);b=bpy.context.object;me=b.data;me.materials.append(m);bpy.data.objects.remove(b)
    A=np.array(caja,float);v=np.array(viento,float);T_=(nace or count)/60
    for j in range(n):
        o=bpy.data.objects.new('Copo',me);sc.collection.objects.link(o);o.scale=(q.uniform(*r)*q.uniform(.7,1.3),)*3;vv=v*q.uniform(.6,1.35)+q.normal(0,2.2,3)*(1,1,.7);p=q.uniform(A[0],A[1])
        L=A[1]-A[0];p0=p-vv*T_/2*q.uniform(.2,1.8);o.visible_shadow=False
        for f in (1,count):o.location=p0+vv*(f/60);o.keyframe_insert('location',frame=f)
        lin(o)
        if ancla:o.parent=ancla
def frio(sc,luz=1.,muro=60,fondo=True):
    ice=mat('Pared de congelador',(.40,.55,.72),.5);mist_noise(ice,.35,.5,.35)
    box('Pared',(0,muro,20),(120,2,90),ice);
    for x in np.arange(-54,55,18):box('Costilla',(x,muro-1.3,20),(1.1,.8,90),ice,.35)
    met=mat('Parrilla',(.72,.80,.88),.3,Metallic=.6);hie=mat('Hielo',(.72,.88,1.),.12,**{'Transmission Weight':.55,'IOR':1.31,'Subsurface Weight':.1});q=np.random.default_rng(8)
    for x in np.arange(-48,49,4.):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.32,depth=62,location=(x,muro-31,37.5),rotation=(pi/2,0,0));put(bpy.context.object,met)
        for _ in range(3):
            l=q.uniform(1.5,8.5);bpy.ops.mesh.primitive_cone_add(vertices=14,radius1=q.uniform(.35,.8),radius2=.03,depth=l,location=(x+q.uniform(-.5,.5),q.uniform(muro-40,muro-6),37.3-l/2),rotation=(pi,0,0));o=bpy.context.object;o.data.shade_smooth();put(o,hie)
    area(sc,'Tubo frio',(0,muro-22,36.5),(0,muro-26,0),34,15500*luz,(.62,.82,1.))
    area(sc,'Contraluz',(-24,muro-12,22),(0,8,2),16,24000*luz,(.45,.70,1.))

def escarcha(d,a=.50,b=.80,mx=.7):
    # menos escarcha: que se vea el dorado del pollo
    for o in [d['ob']]+[o for o,_,_ in d['ojos']]:
        for sl in o.material_slots:
            nt=sl.material.node_tree;x=nt.nodes.get('escarcha')
            if x: r=x.inputs[0].links[0].from_node;r.inputs['From Min'].default_value=a;r.inputs['From Max'].default_value=b;r.inputs['To Max'].default_value=mx
