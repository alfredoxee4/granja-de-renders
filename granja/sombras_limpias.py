#!/usr/bin/env python3
"""Quita los puntitos negros de las piezas que solo recogen sombra («shadow catcher»), que ademas cambian de sitio en cada cuadro.

    v/bin/python granja/sombras_limpias.py escena.blend salida.blend

Salen porque Blender divide la luz «con la pieza» entre la luz «sin la pieza», y en un plastico negro o brillante las dos son casi cero. Subir las
muestras no los quita. Aqui esas piezas se ven blancas y mates SOLO desde la camara; para los reflejos y la luz que rebota siguen con su material de
siempre, asi que lo que vuela delante no cambia. Va al final de todo, antes de limpiar.py.
"""
import sys


def transparente(m):
    for n in m.node_tree.nodes:
        if n.type in ('BSDF_TRANSPARENT', 'HOLDOUT'): return True
        if n.type == 'BSDF_PRINCIPLED' and (n.inputs['Alpha'].is_linked or n.inputs['Alpha'].default_value < .999): return True
    return False


def sombras_limpias(escena):
    hechos = {}
    for o in escena.objects:
        if o.type != 'MESH' or not o.is_shadow_catcher: continue
        for s in o.material_slots:
            m = s.material
            if m is None or m.get('sombra_limpia'): continue
            if m not in hechos:
                hechos[m] = None
                if m.node_tree and not transparente(m):
                    c = m.copy(); c.name = m.name + '_sombra'; c['sombra_limpia'] = True; nt = c.node_tree; fin = nt.get_output_node('CYCLES'); de = fin.inputs['Surface'].links
                    if de:
                        antes = de[0].from_socket; mate = nt.nodes.new('ShaderNodeBsdfDiffuse'); mate.inputs['Color'].default_value = (.8, .8, .8, 1)
                        rayo = nt.nodes.new('ShaderNodeLightPath'); mezcla = nt.nodes.new('ShaderNodeMixShader')
                        nt.links.new(rayo.outputs['Is Camera Ray'], mezcla.inputs[0]); nt.links.new(antes, mezcla.inputs[1]); nt.links.new(mate.outputs[0], mezcla.inputs[2]); nt.links.new(mezcla.outputs[0], fin.inputs['Surface']); hechos[m] = c
            if hechos[m]: s.link = 'OBJECT'; s.material = hechos[m]
    print(escena.name, 'materiales con la sombra limpia:', sum(c is not None for c in hechos.values()), 'de', len(hechos))


if __name__ == '__main__':
    import bpy
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1], load_ui=False)
    for e in bpy.data.scenes:
        if any(o.type == 'MESH' and o.is_shadow_catcher for o in e.objects): sombras_limpias(e)
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=True)
