"""Se acaba la era de hielo: la freidora de aire es un amanecer, se les derrite la escarcha y se acuestan como en la playa."""
from congelador import *
N=300
def rejilla(m,p=1.05,r=.27):
    nt=m.node_tree;n=nt.nodes;co=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/p,1/p,1/p);fr=n.new('ShaderNodeVectorMath');fr.operation='FRACTION';su=n.new('ShaderNodeVectorMath');su.operation='SUBTRACT';su.inputs[1].default_value=(.5,.5,.5);se=n.new('ShaderNodeSeparateXYZ');cm=n.new('ShaderNodeCombineXYZ');le=n.new('ShaderNodeVectorMath');le.operation='LENGTH';mr=n.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs['From Min'].default_value=r;mr.inputs['From Max'].default_value=r+.07
    L=nt.links.new;L(co.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],fr.inputs[0]);L(fr.outputs[0],su.inputs[0]);L(su.outputs[0],se.inputs[0]);L(se.outputs[0],cm.inputs[0]);L(se.outputs[1],cm.inputs[1]);L(cm.outputs[0],le.inputs[0]);L(le.outputs['Value'],mr.inputs[0])
    b=n['Principled BSDF'];mx=n.new('ShaderNodeMix');mx.data_type='RGBA';L(mr.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=(.001,.001,.001,1);mx.inputs[7].default_value=b.inputs['Base Color'].default_value[:];L(mx.outputs[2],b.inputs['Base Color'])
    mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=b.inputs['Specular IOR Level'].default_value;L(mr.outputs[0],mu.inputs[0]);L(mu.outputs[0],b.inputs['Specular IOR Level']);bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.9;bp.inputs['Distance'].default_value=.10;L(mr.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
def escena():
    sc,cam=setup(4,N,(.020,.017,.016))
    met=mat('Canasta',(.030,.030,.033),.36,Metallic=.35,**{'Specular IOR Level':.6});rejilla(met);par=mat('Pared canasta',(.045,.045,.05),.40,Metallic=.55)
    box('Piso',(0,2,-.5),(60,60,1),met)
    for nm,l,t in (('Fondo',(0,17,9),(40,1,24)),('Lado i',(-13,2,9),(1,40,24)),('Lado d',(13,2,9),(1,40,24)),('Techo',(0,2,19),(40,44,1))):box(nm,l,t,par,.4)
    for x in np.arange(-12,13,3.):box('Ranura',(x,16.6,7),(.5,.7,13),mat('Ranura',(.012,.012,.012),.6),.2)
    # la resistencia: el sol
    cu=bpy.data.curves.new('Resistencia','CURVE');cu.dimensions='3D';cu.bevel_depth=.30;cu.bevel_resolution=5;sp=cu.splines.new('POLY');Q=[(cos(t)*(1.9+t*.40),sin(t)*(1.9+t*.40)) for t in np.linspace(0,2*pi*3.1,260)];sp.points.add(len(Q)-1)
    for q,(x,y) in zip(sp.points,Q):q.co=(x,y,0,1)
    re=bpy.data.objects.new('Resistencia',cu);sc.collection.objects.link(re);re.location=(0,8.5,16.2);re.rotation_euler=(rad(16),0,0);mr=mat('Al rojo',(.06,.05,.05),.5,**{'Emission Color':(1,.115,.012,1)});put(re,mr)
    luz=area(sc,'Sol',(0,7,15.2),(0,1.5,0),10,1,(1,.50,.20)) or [o for o in sc.objects if o.name.startswith('Sol')][0]
    fr=area(sc,'Luna',(-9,-16,12),(0,1,2),8,1,(.55,.75,1.)) or [o for o in sc.objects if o.name.startswith('Luna')][0]
    ke=area(sc,'Ventanita',(6,-17,17),(0,1,1),9,1,(1.,.94,.85)) or [o for o in sc.objects if o.name.startswith('Ventanita')][0]
    for f in range(1,N+1,3):
        a=ramp(f,10,72);h=.94+.06*sin(f*.23)
        b=mr.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];b.default_value=.05+5.2*a**1.5*h;b.keyframe_insert('default_value',frame=f)
        key(luz.data,'energy',f,40+7800*a*h*(1-.62*ramp(f,120,215)));key(fr.data,'energy',f,60+4200*(1-ramp(f,30,95)));key(ke.data,'energy',f,60+7800*ramp(f,50,200))
    MONT[:]=[]
    P_=[(5,-3.35,.9,-58,-1,0,1.3),(6,3.5,4.0,-124,1,12,1.3),(1,-1.0,9.0,-76,-1,26,1.2),(4,.75,-3.7,-132,1,40,1.45)]
    for i,x0,y0,yw,ld,de,eye in P_:
        d=actor(sc,i,None,True,1,eye);ms=[]
        for o in [d['ob']]+[o for o,_,_ in d['ojos']]:ms+=[s_.material for s_ in o.material_slots]
        for m in set(ms):
            nt=m.node_tree;x=nt.nodes['escarcha'];r=x.inputs[0].links[0].from_node;hs=x.inputs[6].links[0].from_node;b=nt.nodes['Principled BSDF']
            for f in range(1,N+1,4):
                a=ramp(f,46+de*.5,140+de*.6);g=ramp(f,120,245);p_=1-ramp(f,60,230)
                for so,v in ((r.inputs['To Max'],.92*(1-a)),(r.inputs['From Min'],.40+.24*a),(r.inputs['From Max'],.66+.22*a),(b.inputs['Roughness'],.60-.25*g),(b.inputs['Specular IOR Level'],.16+.34*g)):so.default_value=v;so.keyframe_insert('default_value',frame=f)
                hs.inputs[7].default_value=(*[c*(1+q*p_)*(1-.0*g) for c,q in zip(dl.GAN,(.16,.42,1.05))],1);hs.inputs[7].keyframe_insert('default_value',frame=f)
        for f in range(1,N+1):
            t=f-de;mira=ramp(f,22+de*.3,48+de*.3)*(1-ramp(t,84,104));echa=ramp(t,86,116);aco=pulse(t,128,10)-pulse(t,142,9);tir=(1-ramp(f,30,60))*.035*sin(f*2.4+i);feliz=ramp(t,122,140)
            resp=.5-.5*cos((f+de*2)*2*pi/76);z=.55*jump(t,88,112)
            pose(d,f,x0+tir,y0,yw+4*aco*ld+8*sin(f*.03)*(1-echa)*(i==4),roll=ld*(84*echa+4*aco)+tir*30,pitch=2+5*mira-4*pulse(t,96,12),z=z,neck=6+17*mira-5*feliz,head=3+12*mira-4*feliz,turn=4*mira*ld,tail=5*sin(f*.09+i)+9*feliz,step=8*aco+14*pulse(t,98,12)+7*feliz,
                 eye=blink(f,14+i*3,60+i*5)*(1-ramp(t,116,132)))
            s=1+.012*resp*feliz;ar=d['ar'];ar.scale=(s,s,s);ar.keyframe_insert('scale',frame=f)
            if i==4 and f>=262:
                ab=ramp(f,268,277)*(1-.9*pulse(f,287,4))
                for o,sg,mb in d['ojos']:
                    v=ab if o['fuera']==ld*1. else 0.;o.matrix_basis=mb@Matrix.Rotation(rad(-90+v*150)*o['fuera'],4,'X');o.keyframe_insert('rotation_euler',frame=f)
    # aceitito que chispea
    q=np.random.default_rng(4);ac=mat('Aceite',(.95,.55,.16),.08,**{'Transmission Weight':.5,'IOR':1.45});bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);b0=bpy.context.object;me=b0.data;me.shade_smooth();me.materials.append(ac);bpy.data.objects.remove(b0)
    for j in range(150):
        i,x0,y0,*_=P_[j%4];o=bpy.data.objects.new('Chispa',me);sc.collection.objects.link(o);t0=int(q.uniform(135,292));du=int(q.uniform(9,17));a=q.uniform(0,6.28);r0=np.array([2.5*cos(a),2.0*sin(a)]);p=np.array([x0,y0])+r0;v=r0/3*q.uniform(.2,.7);al=q.uniform(.35,1.7);r_=q.uniform(.035,.075)
        for f in range(t0-1,t0+du+2):
            u=(f-t0)/du;vis=0<=u<=1;key(o,'scale',f,(r_ if vis else 0,)*3);u=sat(u);at(o,f,(p[0]+v[0]*u,p[1]+v[1]*u,.12+al*4*u*(1-u)))
    niebla(sc,11,7,.16,(.55,.30,.16),.4,1,N,.10,40,22,3.2);niebla(sc,-7.5,5.5,.065,(.75,.55,.38),.5,2,N,.17,40,16,4.2)
    for f in range(1,N+1):
        a=ramp(f,96,236);q_=ramp(f,232,300);look(cam,(.2+.3*a-.9*q_,-21.5+6.2*a+1.0*q_,5.6+10.6*a-1.9*q_),(.1-.75*q_,3.2-1.9*a-2.3*q_,5.9-5.4*a),lens=26.5+2.0*a+6*q_,fstop=1.2,focus=(.3,.8-1.2*a-2.6*q_,1.6),f=f)
    finish(sc,4)
if __name__=='__main__':escena()
