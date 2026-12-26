# nube.py : nube de tormenta en miniatura (volumen horneado con nodos de geometria). La usa dibuja.py
import bpy, sys, math, time
import os
W,H,SPP,RAYO=int(os.environ['NW']),int(os.environ['NH']),int(os.environ['NS']),os.environ.get('RAYO')=='1'
V1,V2,V3,UM,GAN=[float(q) for q in os.environ.get('P','.50,.32,.22,.27,9').split(',')]
RES=int(os.environ.get('RES','190'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles
cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=False; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
cy.volume_bounces=int(os.environ.get('REB','6')); cy.max_bounces=8; cy.transparent_max_bounces=8
if hasattr(cy,'volume_biased'): cy.volume_biased=os.environ.get('SESGO','0')=='1'
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.film_transparent=True
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
im=sc.render.image_settings; im.file_format='PNG'; im.color_mode='RGBA'; im.color_depth='16'
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(0,-7,0.75); co.rotation_euler=(math.radians(86),0,0); cam.lens=80; cam.sensor_width=36
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value=(1.0,.94,.88,1); bg.inputs[1].default_value=.38
def area(n,loc,tgt,size,e,col):
    import mathutils
    l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=e; l.color=col
    o=bpy.data.objects.new(n,l); o.location=loc; o.rotation_euler=(mathutils.Vector(tgt)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
area('ventana',(1.8,3.0,3.2),(0,0,.3),(3,2),float(os.environ.get("VEN","400")),(.93,.97,1)); area('relleno',(-2.6,-4,3.4),(0,0,.3),(2.5,2.5),210,(1,.95,.9))
# volumen con nodos de geometria
g=bpy.data.node_groups.new('nube','GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
N=g.nodes.new; L=g.links.new
go=N('NodeGroupOutput'); vc=N('GeometryNodeVolumeCube'); mn=(-1.55,-.85,-.45); mx=(1.55,.85,1.15)
vc.inputs['Min'].default_value=mn; vc.inputs['Max'].default_value=mx
for k,a in zip('XYZ',range(3)): vc.inputs['Resolution '+k].default_value=int(RES*(mx[a]-mn[a])/(mx[0]-mn[0]))
sm=N('GeometryNodeSetMaterial'); L(vc.outputs[0],sm.inputs[0]); L(sm.outputs[0],go.inputs[0]); P=N('GeometryNodeInputPosition').outputs[0]
def vm(op,a,b=None):
    n=N('ShaderNodeVectorMath'); n.operation=op
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(tuple,list)): n.inputs[i].default_value=x
        else: L(x,n.inputs[i])
    return n
def mt(op,a,b=None,c=None):
    n=N('ShaderNodeMath'); n.operation=op
    for i,x in enumerate((a,b,c)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: L(x,n.inputs[i])
    return n.outputs[0]
tv=N('ShaderNodeValue'); T=tv.outputs[0]
BL={'a':[((0,0,.16),(.66,.50,.44)),((-.54,.02,.05),(.46,.40,.34)),((.56,-.02,.07),(.48,.40,.36)),((-.25,-.06,.42),(.40,.36,.36)),((.22,-.04,.52),(.42,.38,.38)),((-.95,0,-.03),(.30,.28,.23)),((.98,0,-.02),(.32,.30,.24)),((.62,.02,.36),(.30,.30,.28)),((-.62,0,.30),(.28,.28,.26))],
'b':[((0,0,.14),(.60,.48,.40)),((-.46,.02,.10),(.44,.40,.38)),((.48,-.02,.12),(.46,.40,.40)),((-.10,-.05,.46),(.46,.40,.42)),((.36,-.04,.40),(.34,.34,.34)),((-.84,0,.0),(.32,.30,.26)),((.86,0,.0),(.34,.32,.27)),((-.44,0,.36),(.30,.30,.28))]}
blobs=BL[os.environ.get('FORMA','a')]
val=None
for c,r in blobs:
    f=mt('SUBTRACT',1.0,vm('LENGTH',vm('DIVIDE',vm('SUBTRACT',P,c).outputs[0],r).outputs[0]).outputs['Value']); val=f if val is None else mt('SMOOTH_MAX',val,f,.22)
def drift(sp):
    c=N('ShaderNodeCombineXYZ')
    for i,s in enumerate(sp): L(mt('MULTIPLY',T,s),c.inputs[i])
    return vm('ADD',P,c.outputs[0]).outputs[0]
def vor(scale,sp):
    n=N('ShaderNodeTexVoronoi'); n.feature='F1'; n.voronoi_dimensions='3D'; n.inputs['Scale'].default_value=scale; L(drift(sp),n.inputs['Vector']); return n.outputs['Distance']
def noi(scale,det,sp,ty='FBM'):
    n=N('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.noise_type=ty; n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=.6
    L(drift(sp),n.inputs['Vector']); L(mt('MULTIPLY',T,.25),n.inputs['W']); return n.outputs[0]
wv=N('ShaderNodeTexNoise'); wv.noise_dimensions='4D'; wv.inputs['Scale'].default_value=2.2; wv.inputs['Detail'].default_value=2; L(P,wv.inputs['Vector']); L(mt('MULTIPLY',T,.2),wv.inputs['W'])
P0=P; P=vm('ADD',P,vm('SCALE',vm('SUBTRACT',wv.outputs[1],(.5,.5,.5)).outputs[0]).outputs[0]); P.node if False else None
P.inputs[1].links[0].from_node.inputs['Scale'].default_value=.28; P=P.outputs[0]
val=mt('SUBTRACT',val,mt('MULTIPLY',vor(3.6,(.03,0,-.10)),V1)); val=mt('SUBTRACT',val,mt('MULTIPLY',vor(8.0,(.02,0,-.13)),V2)); val=mt('SUBTRACT',val,mt('MULTIPLY',vor(17.0,(.02,0,-.15)),V3))
val=mt('SUBTRACT',val,mt('MULTIPLY',mt('SUBTRACT',noi(11.0,5,(.02,0,-.12)),.5),.30))
sep=N('ShaderNodeSeparateXYZ'); L(P0,sep.inputs[0]); val=mt('SMOOTH_MIN',val,mt('MULTIPLY',mt('ADD',sep.outputs[2],.27),2.6),.12)
den=mt('MAXIMUM',mt('MINIMUM',mt('MULTIPLY',mt('ADD',val,UM),GAN),1.0),0.0); L(den,vc.inputs['Density'])
m=bpy.data.materials.new('nube'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
o=nt.nodes.new('ShaderNodeOutputMaterial'); pv=nt.nodes.new('ShaderNodeVolumePrincipled'); nt.links.new(pv.outputs[0],o.inputs['Volume'])
pv.inputs['Density'].default_value=float(os.environ.get('DEN','30')); pv.inputs['Anisotropy'].default_value=.3
tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sx.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(sx.outputs[2],mr.inputs[0]); mr.inputs[1].default_value=-.3; mr.inputs[2].default_value=.55
rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(mr.outputs[0],rp.inputs[0]); e=rp.color_ramp.elements; e[0].color=(.60,.63,.70,1); e[1].color=(.93,.94,.955,1); nt.links.new(rp.outputs[0],pv.inputs['Color'])
sm.inputs['Material'].default_value=m
me=bpy.data.meshes.new('n'); ob=bpy.data.objects.new('nube',me); sc.collection.objects.link(ob); md=ob.modifiers.new('g','NODES'); md.node_group=g
if RAYO:                                                            # solo la luz del relampago, para sumarla aparte
    bg.inputs[1].default_value=0
    for q in [q for q in sc.collection.objects if q.type=='LIGHT']: bpy.data.objects.remove(q)
    for loc,e in (((-.30,-.05,.10),30),((.38,-.02,.22),22),((.02,.10,.42),14)):
        l=bpy.data.lights.new('r','POINT'); l.energy=e; l.color=(.80,.89,1); l.shadow_soft_size=.06; q=bpy.data.objects.new('r',l); q.location=loc; sc.collection.objects.link(q)
def cuadro(t,ruta):
    tv.outputs[0].default_value=t; sc.render.filepath=ruta; bpy.ops.render.render(write_still=True)
