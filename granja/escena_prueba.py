# Escena de prueba para medir maquinas: un carrito de juguete generico hecho con piezas simples (nada de la familia ni de marcas).
# uso: escena_prueba.py salida.blend [cuadros]
import bpy, math, sys, random
sal = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 240
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(4)
def mat(n, col, rug=0.4, met=0.0, barniz=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met
    if barniz: b.inputs['Coat Weight'].default_value = barniz; b.inputs['Coat Roughness'].default_value = 0.05
    return m
NAR = mat('naranja', (1.0, 0.22, 0.01), 0.35, 0, 1.0); NEG = mat('negro', (0.02, 0.02, 0.022), 0.5); GOM = mat('goma', (0.012, 0.012, 0.013), 0.75); ACE = mat('acero', (0.75, 0.76, 0.78), 0.22, 1.0); AZU = mat('azul', (0.02, 0.18, 0.8), 0.3, 0, 1.0); BLA = mat('blanco', (0.9, 0.9, 0.9), 0.45)
def pieza(o, m, bis=0.03, seg=4):
    o.data.materials.append(m)
    if bis: b = o.modifiers.new('b', 'BEVEL'); b.width = bis; b.segments = seg; b.limit_method = 'ANGLE'
    bpy.ops.object.shade_auto_smooth(); return o
def caja(p, t, m, r=(0, 0, 0), bis=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=r); o = bpy.context.object; o.scale = t; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return pieza(o, m, bis)
def cil(p, ra, l, m, r=(0, 0, 0), v=96, bis=0.012):
    bpy.ops.mesh.primitive_cylinder_add(radius=ra, depth=l, vertices=v, location=p, rotation=r); return pieza(bpy.context.object, m, bis)
P = []
P += [(caja((0, 0, .42), (1.0, 2.9, .16), NEG), (0, 0, 0))]
P += [(caja((0, -1.95, .46), (.52, 1.15, .2), NAR, bis=.09), (0, -1.6, .3)), (caja((0, -2.55, .3), (1.75, .42, .05), NAR), (0, -2.2, 0)), (caja((.62, .1, .52), (.34, 1.7, .36), NAR, bis=.1), (1.3, 0, .2)), (caja((-.62, .1, .52), (.34, 1.7, .36), NAR, bis=.1), (-1.3, 0, .2))]
P += [(caja((0, .62, .85), (.7, .14, .85), NEG, (-.25, 0, 0), .06), (0, .4, 1.5)), (caja((0, .25, .58), (.7, .75, .12), NEG, bis=.05), (0, 0, 1.2)), (caja((0, 1.62, 1.12), (1.5, .38, .05), AZU), (0, 1.4, 1.0)), (caja((.6, 1.6, .8), (.05, .3, .6), NEG), (.4, 1.4, .6)), (caja((-.6, 1.6, .8), (.05, .3, .6), NEG), (-.4, 1.4, .6))]
bpy.ops.mesh.primitive_torus_add(major_radius=.24, minor_radius=.035, major_segments=96, minor_segments=24, location=(0, -.55, 1.0), rotation=(1.1, 0, 0)); P += [(pieza(bpy.context.object, NEG, 0), (0, -.4, 1.4))]
P += [(cil((0, -.75, .8), .03, .6, ACE, (1.1, 0, 0)), (0, -.6, .9))]
R = []
for x, y, ra, an in ((.98, -1.55, .36, .3), (-.98, -1.55, .36, .3), (1.02, 1.2, .43, .42), (-1.02, 1.2, .43, .42)):
    bpy.ops.object.empty_add(location=(x, y, ra)); e = bpy.context.object; d = (1.5 if x > 0 else -1.5, -.5 if y < 0 else .6, 0); s = 1 if x > 0 else -1
    bpy.ops.mesh.primitive_torus_add(major_radius=ra * .74, minor_radius=ra * .27, major_segments=128, minor_segments=40, rotation=(0, math.pi / 2, 0)); g = pieza(bpy.context.object, GOM, 0); g.scale = (1, 1, an / (ra * .54)); H = [g, cil((0, 0, 0), ra * .55, an * .9, NAR, (0, math.pi / 2, 0)), cil((s * an * .47, 0, 0), ra * .16, .05, ACE, (0, math.pi / 2, 0), 6)]
    for k in range(5): a = k * math.tau / 5; H.append(cil((s * an * .46, math.cos(a) * ra * .36, math.sin(a) * ra * .36), .03, .05, ACE, (0, math.pi / 2, 0), 6, .004))
    for k in range(36): a = k * math.tau / 36; H.append(caja((0, math.cos(a) * ra * 1.0, math.sin(a) * ra * 1.0), (an * .82, .035, .03), GOM, (a, 0, 0), .006))
    for h in H: h.parent = e
    P.append((e, d)); R.append(e)
for k in range(24): P.append((cil((random.choice((-.48, .48)), -1.3 + k * .115, .53), .022, .04, ACE, v=6, bis=.004), (random.uniform(-.5, .5), random.uniform(-.3, .3), random.uniform(1.0, 2.4))))
bpy.ops.object.empty_add(location=(0, 0, .5)); G = bpy.context.object
for o, d in P:
    m = o.matrix_world.copy(); o.parent = G; o.matrix_parent_inverse = G.matrix_world.inverted(); b = o.location.copy()
    for f, k in ((1, 1.0), (int(N * .15), 1.0), (int(N * .55), 0.0), (N, 0.0)): o.location = (b[0] + d[0] * k, b[1] + d[1] * k, b[2] + d[2] * k); o.keyframe_insert('location', frame=f)
for e in R: e.rotation_euler = (0, 0, 0); e.keyframe_insert('rotation_euler', frame=int(N * .55)); e.rotation_euler = (-6 * math.pi, 0, 0); e.keyframe_insert('rotation_euler', frame=N)
for f, a in ((1, -.5), (N, 1.1)): G.rotation_euler = (0, 0, a); G.keyframe_insert('rotation_euler', frame=f)
def luz(p, t, e, col, r): d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.size = t; d.color = col; o = bpy.data.objects.new('l', d); o.location = p; o.rotation_euler = r; sc.collection.objects.link(o)
luz((-4, -4, 5), 3, 700, (1, .95, .88), (.8, 0, -.8)); luz((5, -2, 3), 2, 300, (.8, .9, 1), (1.1, 0, 1.2)); luz((0, 5, 4), 3, 500, (1, 1, 1), (-1.0, 0, 0))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -.02)); bpy.context.object.is_shadow_catcher = True
c = bpy.data.cameras.new('c'); c.lens = 42; o = bpy.data.objects.new('c', c); o.location = (6.2, -8.6, 4.6); sc.collection.objects.link(o); sc.camera = o
from mathutils import Vector; o.rotation_euler = (Vector((0, 0, .75)) - o.location).to_track_quat('-Z', 'Y').to_euler()
sc.frame_start, sc.frame_end = 1, N; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.fps = 1080, 1920, 60; r.film_transparent = True; r.use_motion_blur = True; r.motion_blur_shutter = .5
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.seed = 7; sc.cycles.use_animated_seed = False; sc.view_settings.view_transform = 'AgX'
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=sal, compress=True); print('guardada', sal, len(sc.objects), 'objetos')
