import bpy
def probar():
    import subprocess
    p=bpy.context.preferences.addons['cycles'].preferences
    modes=[]
    for t in ('OPTIX','CUDA'):
        try:
            p.compute_device_type=t
            p.refresh_devices()
            modes.append(str([(x.name,x.type) for x in p.devices]))
        except Exception as exc: modes.append(str(exc))
    return str(bpy.app.version_string)+' '+str(modes)

from pathlib import Path
import os, numpy as np, time, math
from mathutils import Vector, Matrix
from math import pi
ROT=Matrix.Rotation(pi/2,4,'X')
def xyz(v):
    return Vector((float(v[0]),-float(v[2]),float(v[1])))
def datos(file):
    a=np.fromfile(file,'<u4')
    tag,n,m,nmap,nv,ni,nm,nf=map(int,a[:8])
    assert tag==20270101 and nf==360
    t=8
    items=a[t:t+n*6].reshape(n,6);t+=n*6
    mats=a[t:t+m*8].reshape(m,8);t+=m*8
    verts=a[t:t+nv].view('<f').reshape(-1,8);t+=nv
    idx=a[t:t+ni];t+=ni
    imgs=[]
    for i in range(nmap):
        w,h=map(int,a[t:t+2]);w=w&65535;t+=2
        n=w*h*(1+i%2)
        imgs.append(a[t:t+n].view('uint16' if i%2 else 'uint8').reshape(h,w,4));t+=n
    assert len(a)-t==(4*nf+1)*696
    clock=a[t:].view('<f').reshape(-1,696)
    return items,mats,verts,idx,imgs,clock
def image(name,data,normal):
    h,w=data.shape[:2]
    im=bpy.data.images.new(name,width=w,height=h,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color' if normal else 'sRGB'
    pix=data[::-1].astype('float32')/(65535 if normal else 255)
    pix[...,3]=1
    im.pixels.foreach_set(pix.ravel())
    im.update()
    return im
def build_materials(mats,imgs,variante):
    nombres=['Roble','Galleta','Trufa','Crema','Espresso','Esmalte','Acero','Porcelana','Goma','Azulejo','Lino','Corcho','Arce','Cantos','Latón','Cacao','Piloto','Lechada','Papel','Migas','Bandeja','Regla','Cintas','Ventana']
    maps=[image(nombres[i//2]+(' · relieve' if i%2 else ' · color'),arr,i%2) for i,arr in enumerate(imgs)]
    out=[]
    for i,raw in enumerate(mats):
        v=raw.view('<f'); c=list(map(float,v[:3]))+[1.0]
        mat=bpy.data.materials.new(nombres[i]);mat.use_nodes=True
        nodes=mat.node_tree.nodes; link=mat.node_tree.links.new
        sh=nodes.get('Principled BSDF')
        sh.inputs['Roughness'].default_value=float(v[3])
        sh.inputs['Metallic'].default_value=float(v[5])
        sh.inputs['Coat Weight'].default_value=float(v[6])
        sh.inputs['Coat Roughness'].default_value=0.145
        sh.inputs['Specular IOR Level'].default_value=float(v[7])*0.48
        sh.inputs['Base Color'].default_value=c
        if variante:
            def picture(idx,y):
                node=nodes.new('ShaderNodeTexImage');node.location=(-780,y)
                node.image=maps[idx];node.extension='MIRROR';node.interpolation='Linear'
                return node.outputs['Color']
            k=int(raw[4])-1
            tint=nodes.new('ShaderNodeMixRGB');tint.location=(-390,240);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
            tint.inputs[2].default_value=c
            link(picture(k,220),tint.inputs[1]);link(tint.outputs[0],sh.inputs['Base Color'])
            nm=nodes.new('ShaderNodeNormalMap');nm.location=(-320,-190)
            nm.inputs['Strength'].default_value={0:0.79,1:0.82,2:0.75,3:0.48,4:0.23,5:0.56,7:0.57,13:0.76}.get(i,0.62)
            link(picture(k+1,-130),nm.inputs['Color']);link(nm.outputs[0],sh.inputs['Normal'])
            if i in [1,13,19]:
                sh.inputs['Subsurface Weight'].default_value=0.05
                sh.inputs['Subsurface Scale'].default_value=0.0035
            if i in [6,14,20]: sh.inputs['Anisotropic'].default_value=0.34
        if i==16:
            sh.inputs["Base Color"].default_value=(0.004,0.045,0.009,1)
            for linkIn in list(sh.inputs["Base Color"].links):mat.node_tree.links.remove(linkIn)
            sh.inputs['Emission Color'].default_value=(0.044,1.0,0.21,1)
            for k,w in [(0,0.0),(161,0.0),(165,2.72),(360,2.72)]:
                em=sh.inputs['Emission Strength'];em.default_value=w;em.keyframe_insert('default_value',frame=k)
        if i==23:
            sh.inputs['Emission Color'].default_value=(0.88,0.937,1,1)
            sh.inputs['Emission Strength'].default_value=2.6
        out.append(mat)
    return out
def meshob(name,vert,inds,mat):
    mesh=bpy.data.meshes.new(name)
    mesh.vertices.add(len(vert))
    mesh.vertices.foreach_set('co',np.ascontiguousarray(vert[:,:3]).ravel())
    mesh.loops.add(len(inds))
    mesh.loops.foreach_set('vertex_index',np.ascontiguousarray(inds,dtype=np.int32))
    mesh.polygons.add(len(inds)//3)
    mesh.polygons.foreach_set('loop_start',np.arange(0,len(inds),3,dtype=np.int32))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(inds)//3,dtype=np.bool_))
    mesh.update()
    uv=mesh.uv_layers.new(name='UV')
    uv.uv.foreach_set('vector',np.ascontiguousarray(vert[inds,6:8]).ravel())
    mesh.normals_split_custom_set_from_vertices(vert[:,3:6].tolist())
    mesh.materials.append(mat)
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    ob.rotation_mode='QUATERNION';ob.matrix_world=ROT
    return ob
def light(name,typ,pos,aim,power,color,w,h):
    lamp=bpy.data.lights.new(name,typ)
    ob=bpy.data.objects.new(name,lamp);bpy.context.collection.objects.link(ob)
    lamp.energy=power;lamp.color=color
    if typ=='AREA':
        lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h
    if typ=='SUN':lamp.angle=math.radians(w)
    ob.location=xyz(pos)
    ob.rotation_euler=(xyz(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob
def armar(variante,frames,samples,folder='/root',gpu=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=100
    scene.render.fps=60;scene.render.fps_base=1
    scene.frame_start=0;scene.frame_end=359
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8';scene.render.image_settings.compression=14
    scene.render.use_persistent_data=True
    scene.render.use_motion_blur=True;scene.render.motion_blur_shutter=0.28
    scene.cycles.samples=samples;scene.cycles.max_bounces=6
    scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=4;scene.cycles.transparent_max_bounces=9
    scene.cycles.sample_clamp_indirect=5.0;scene.cycles.blur_glossy=0.47
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=0.020
    scene.cycles.adaptive_min_samples=min(20,samples)
    scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.denoising_use_gpu=gpu
    scene.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    scene.cycles.denoising_prefilter='ACCURATE';scene.cycles.use_animated_seed=False
    if gpu:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='CUDA'
        prefs.refresh_devices()
        for dev in prefs.devices:dev.use=dev.type=='CUDA'
        assert any(d.use and d.type=='CUDA' for d in prefs.devices), 'CUDA no disponible'
        scene.cycles.device='GPU'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=0.05
    scene.world=bpy.data.worlds.new('Luz de mañana');scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(0.55,0.65,0.81,1);bg.inputs[1].default_value=0.52
    light('Sol','SUN',(-0.82,0.96,0.39),(0,0,0),4.66,(1,0.826,0.63),6.4,0)
    light('Ventanal','AREA',(-2.1,5.18,3.8),(1.8,0.45,0.0),189,(0.835,0.906,1),7.9,3.8)
    light('Contorno','AREA',(6.97,3.96,-1.96),(5.9,0.75,0),73,(1,0.879,0.738),3.35,1.8)
    light('Rebote','AREA',(9.83,2.1,3.12),(6.54,1.0,0.0),34,(1,0.938,0.78),0.78,3.44)
    items,materials,verts,index,imgs,clock=datos(Path(folder)/f'cafe-{variante}.dat')
    mats=build_materials(materials,imgs,variante)
    dynamic=[]
    for i,row in enumerate(items):
        a,b,offset,count,mat,k=map(int,row)
        ob=meshob(f'{i:02d} · {mats[mat].name}',verts[a:a+b],index[offset:offset+count],mats[mat])
        if k: dynamic.append((ob,k))
    data=bpy.data.cameras.new('Cámara de sobremesa')
    camera=bpy.data.objects.new('Dolly',data);bpy.context.collection.objects.link(camera)
    scene.camera=camera;camera.rotation_mode='QUATERNION'
    data.sensor_fit='VERTICAL';data.sensor_height=36
    data.lens=18/math.tan(math.radians(clock[0,3]/2))
    data.dof.use_dof=True;data.dof.aperture_fstop=0.84;data.dof.aperture_blades=9
    times=sorted(set(j for f in frames for j in range(max(0,f*4-1),min(f*4+2,1441))))
    prev={}
    for j in times:
        f=j/4;tick=clock[j]
        loc=xyz(tick[:3]);look=xyz(tick[4:7])
        camera.location=loc;camera.rotation_quaternion=(look-loc).to_track_quat('-Z','Y')
        data.dof.focus_distance=float(tick[7])
        camera.keyframe_insert('location',frame=f)
        camera.keyframe_insert('rotation_quaternion',frame=f)
        data.dof.keyframe_insert('focus_distance',frame=f)
        poses=tick[8:].reshape(-1,4,4)
        for ob,k in dynamic:
            trans=ROT@Matrix(poses[k].T.tolist())
            loc,q,scale=trans.decompose()
            if k==31 and (f<=177 or f>=313):scale.x=scale.z=0.0001
            if k==33 and (f<310 or f>=326):scale.x=scale.z=0.0001
            if 40<=k<43 and (f<188 or f>=341):loc.z=float(poses[32,3,1])-0.017
            if k in prev and q.dot(prev[k])<0:q.negate()
            prev[k]=q.copy()
            ob.location=loc;ob.rotation_quaternion=q;ob.scale=scale
            for attr in ['location','rotation_quaternion','scale']:ob.keyframe_insert(attr,frame=f)
    if max(frames)>=204:vapor()
    scene.cycles.volume_bounces=1
    scene.frame_set(int(frames[0]))
    return scene
def producir(variante,cuadros,samples,t0):
    s=armar(variante,cuadros,samples)
    print('Escena',variante,'lista',round(time.monotonic()-t0,2),flush=True)
    resultados=[]
    for f in cuadros:
        t=time.monotonic()
        s.frame_set(f)
        s.render.filepath='/tmp/cafetera.png'
        bpy.ops.render.render(write_still=True)
        pixels=Path(s.render.filepath).read_bytes()
        resultados.append((variante,f,pixels,time.monotonic()-t))
        print('Dibujado',variante,f,round(time.monotonic()-t,2),flush=True)
    return resultados

def vapor():
    # Niebla dentro de un volumen 3D sobre la boca de la taza, en coordenadas del mundo.
    bpy.ops.mesh.primitive_cube_add(size=1,location=(6.59,0.26,1.379))
    obj=bpy.context.object;obj.name='Vapor · convección'
    obj.dimensions=(1.25,0.76,1.09)
    ma=bpy.data.materials.new('Vapor a contraluz');ma.use_nodes=True
    tree=ma.node_tree;tree.nodes.clear()
    def node(name):return tree.nodes.new('ShaderNode'+name)
    def signal(to,value):
        if isinstance(value,bpy.types.NodeSocket):tree.links.new(value,to)
        else:to.default_value=value
    def calc(op,a,b):
        p=node('Math');p.operation=op;signal(p.inputs[0],a);signal(p.inputs[1],b)
        return p.outputs[0]
    def vec(op,a,b):
        p=node('VectorMath');p.operation=op;signal(p.inputs[0],a);signal(p.inputs[1],b)
        return p.outputs[0]
    def split(p):
        s=node('SeparateXYZ');signal(s.inputs[0],p)
        return tuple(s.outputs)
    def advect(a,z0,z1):
        q=node('VectorMath');q.operation='ADD';signal(q.inputs[0],a)
        for f,z in [(0,0),(172,z0),(360,z1)]:
            q.inputs[1].default_value=(0,0,z)
            q.inputs[1].keyframe_insert('default_value',frame=f)
        return q.outputs[0]
    pos=node('TexCoord').outputs['Generated']
    x,y,z=split(pos)
    noise=node('TexNoise');noise.noise_dimensions='3D'
    noise.inputs['Scale'].default_value=3.9;noise.inputs['Detail'].default_value=3.3
    noise.inputs['Roughness'].default_value=0.53
    signal(noise.inputs['Vector'],advect(vec('MULTIPLY',pos,(1,0.74,0.67)),0,-1.64))
    disturbance=vec('SUBTRACT',noise.outputs['Color'],(0.5,0.5,0.5))
    bend=vec('ADD',pos,vec('MULTIPLY',disturbance,(0.71,0.86,0.0)))
    xx,yy,zz=split(bend)
    def wisp(cx,cy,width):
        a=calc('DIVIDE',calc('SUBTRACT',xx,cx),width)
        b=calc('DIVIDE',calc('SUBTRACT',yy,cy),0.105)
        d=calc('ADD',calc('MULTIPLY',a,a),calc('MULTIPLY',b,b))
        return calc('MAXIMUM',0,calc('SUBTRACT',1,d))
    plumes=calc('ADD',wisp(0.395,0.498,0.067),calc('MULTIPLY',wisp(0.588,0.50,0.045),0.74))
    fade=calc('POWER',calc('MAXIMUM',0,calc('SUBTRACT',1,z)),1.38)
    fade=calc('MULTIPLY',fade,calc('MINIMUM',1,calc('MULTIPLY',z,10.0)))
    factor=node('Value').outputs[0]
    for f,w in [(0,0),(205,0),(246,0.9),(312,1.25),(360,1.08)]:
        factor.default_value=w;factor.keyframe_insert('default_value',frame=f)
    d=calc('MULTIPLY',calc('MULTIPLY',plumes,fade),factor)
    shader=node('VolumePrincipled')
    signal(shader.inputs['Density'],calc('MULTIPLY',d,0.94))
    shader.inputs['Color'].default_value=(0.99,0.97,0.95,1)
    shader.inputs['Emission Color'].default_value=(1,0.938,0.81,1)
    signal(shader.inputs['Emission Strength'],calc('MULTIPLY',d,0.86))
    signal(node('OutputMaterial').inputs['Volume'],shader.outputs[0])
    obj.data.materials.append(ma)
    for j,nd in enumerate(tree.nodes):nd.location=(-2000+(j//6)*210,900-(j%6)*365)
    return obj
