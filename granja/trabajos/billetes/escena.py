# escena.py : billetes, luz de la ventana y sombras en el piso, con la perspectiva medida de la sala. La usa dibuja.py
import bpy, sys, numpy as np, mathutils, time, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import camara as C, lluvia as Q
pct,spp,caja=float(os.environ['PCT']),int(os.environ['MUE']),[float(a) for a in os.environ.get('CAJA','').split(',') if a]; ts=[float(os.environ['T0'])]
TEX=os.environ.get('TEX','billete_granja.png')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=spp; cy.use_adaptive_sampling=False; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
cy.max_bounces=5; cy.diffuse_bounces=3; cy.glossy_bounces=2; cy.transmission_bounces=3; cy.caustics_reflective=cy.caustics_refractive=False
sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.resolution_percentage=100; sc.render.resolution_x=round(1080*pct); sc.render.resolution_y=round(1920*pct)
sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; im=sc.render.image_settings; im.file_format='PNG'; im.color_mode='RGBA'; im.color_depth='8'; im.compression=20
if caja: sc.render.use_border=sc.render.use_crop_to_border=True; b=sc.render; b.border_min_x,b.border_max_x=caja[0]/1080,caja[2]/1080; b.border_min_y,b.border_max_y=1-caja[3]/1920,1-caja[1]/1920
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=C.F/1920*36; cd.clip_start=.05; cd.dof.use_dof=True; cd.dof.focus_distance=3.75; cd.dof.aperture_fstop=float(os.environ.get('FST','4')); co.matrix_world=mathutils.Matrix(C.matriz_blender().tolist())
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(1,.965,.92,1); bg.inputs[1].default_value=float(os.environ.get('AMB','.72'))
def area(loc,tgt,sx,sy,e,col):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=sx,sy; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(mathutils.Vector(tgt)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((-.25,6.1,1.45),(-.2,2.5,.2),1.75,1.45,float(os.environ.get('VEN','120')),(.93,.97,1)); area((.8,-1.2,2.5),(-.3,3.4,.2),2.6,1.6,float(os.environ.get('REL','70')),(1,.95,.89))
def malla(n,V,F,mat,uv=None):
    m=bpy.data.meshes.new(n); m.from_pydata(V.reshape(-1,3).tolist(),[],F.tolist()); m.materials.append(mat); o=bpy.data.objects.new(n,m); sc.collection.objects.link(o)
    if uv is not None: l=m.uv_layers.new(name='uv'); l.data.foreach_set('uv',uv[F.ravel()].ravel().astype(np.float32)); m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    m.update(); return o
mt=bpy.data.materials.new('papel'); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); N=nt.nodes.new; K=nt.links.new
o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); mx.inputs[0].default_value=.24; bs=N('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value=.72; tr=N('ShaderNodeBsdfTranslucent'); tx=N('ShaderNodeTexImage'); tx.image=bpy.data.images.load(os.path.abspath(TEX)); tx.interpolation='Cubic'
hs=N('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=float(os.environ.get('VAL','1.0')); hs.inputs['Saturation'].default_value=1.12; K(tx.outputs[0],hs.inputs['Color']); K(hs.outputs[0],bs.inputs['Base Color']); K(hs.outputs[0],tr.inputs[0]); K(bs.outputs[0],mx.inputs[1]); K(tr.outputs[0],mx.inputs[2]); K(mx.outputs[0],o.inputs[0])
mt2=mt.copy(); [setattr(x.inputs['Value'],'default_value',.74) for x in mt2.node_tree.nodes if x.type=='HUE_SAT']
pm=bpy.data.materials.new('piso'); pm.use_nodes=True; pb=[n for n in pm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; pb.inputs['Base Color'].default_value=(.42,.31,.23,1); pb.inputs['Roughness'].default_value=.6
pl=malla('piso',np.array([[-6,.3,0],[6,.3,0],[6,6.2,0],[-6,6.2,0]],float),np.array([[0,1,2,3]]),pm); pl.is_shadow_catcher=True
import importlib; GU=importlib.import_module(os.environ.get('GUION','guion_sala')); lls=GU.lluvias()
UV=np.stack([Q.U+.5,Q.V+.5],1); obs=[]
for ll in lls:
    n=ll.n; F=(Q.caras[None]+(np.arange(n)*Q.NP)[:,None,None]).reshape(-1,4); obs.append((ll,malla('b',ll.verts(ts[0]),F,mt2 if ll.apoyo is not None else mt,np.tile(UV,(n,1)))))
def pc2(ll,ob,t0,nf,sub):                                              # cache de vertices para tener barrido de movimiento
    import struct; f=os.path.join(os.environ.get('TMPDIR','/tmp'),f'c_{os.getpid()}_{id(ob)}.pc2'); nv=ll.n*Q.NP
    with open(f,'wb') as h:
        h.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,nv,0.,1.,nf))
        for i in range(nf): h.write(ll.verts(t0+(i-1)*sub).reshape(-1,3).astype('<f4').tobytes())
    m=ob.modifiers.new('mc','MESH_CACHE'); m.cache_format='PC2'; m.filepath=f; m.frame_start=0; m.frame_scale=1; m.interpolation='LINEAR'; return f
FPS=60; OBT=float(os.environ.get('OBT','.55')); sc.render.fps=60
if OBT>0: sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=OBT
def cuadro(t,ruta):
    fs=[]
    for ll,ob in obs:
        for m in list(ob.modifiers): ob.modifiers.remove(m)
        fs.append(pc2(ll,ob,t,3,1/FPS))
    sc.frame_set(1); sc.render.filepath=ruta; bpy.ops.render.render(write_still=True); [os.remove(f) for f in fs]
