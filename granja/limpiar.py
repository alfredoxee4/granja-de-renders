#!/usr/bin/env python3
"""Prepara un .blend para subirlo a un sitio publico: lo empaca entero, le quita lo que no sale en el render y muestra lo que lleva dentro.

    python limpiar.py original.blend limpio.blend

Quita fotos de referencia (fondos de camara e imagenes sueltas), textos y todo lo que ninguna escena usa. Deja al lado del .blend limpio una
hoja con TODAS las imagenes que siguen dentro (limpio.imagenes.jpg): hay que mirarla antes de publicar. Avisa si quedan correos o carpetas personales.
"""
import re, sys, tempfile
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from obrero import completa


def hoja(salida, lado=300):
    cuadros = []
    for im in bpy.data.images:
        if im.type in ('RENDER_RESULT', 'COMPOSITING') or not im.size[0]: continue
        w, h = im.size; px = np.empty(w * h * im.channels, 'f4'); im.pixels.foreach_get(px); px = px.reshape(h, w, im.channels)[::-1]
        k = max(w, h) / lado; ys = (np.arange(max(1, int(h / k))) * k).astype(int); xs = (np.arange(max(1, int(w / k))) * k).astype(int); px = px[ys][:, xs]
        px = np.repeat(px[..., :1], 3, 2) if px.shape[2] < 3 else px[..., :3] * px[..., 3:] + .5 * (1 - px[..., 3:]) if px.shape[2] == 4 else px[..., :3]
        c = np.full((lado, lado, 3), .15, 'f4'); c[:px.shape[0], :px.shape[1]] = np.clip(px, 0, 1); cuadros.append(np.pad(c, ((4, 4), (4, 4), (0, 0))))
        print(f'  imagen {len(cuadros)}: {im.name}  {w}x{h}  {"empacada" if im.packed_file or im.source == "GENERATED" else "SIN EMPACAR"}  {im.filepath}')
    if not cuadros: return print('  no lleva ninguna imagen')
    while len(cuadros) % 5: cuadros.append(np.zeros_like(cuadros[0]))
    g = np.vstack([np.hstack(cuadros[i:i + 5]) for i in range(0, len(cuadros), 5)]); g = np.dstack([g, np.ones(g.shape[:2], 'f4')])[::-1]
    n = bpy.data.images.new('_hoja', g.shape[1], g.shape[0]); n.pixels.foreach_set(g.astype('f4').ravel()); n.filepath_raw = str(salida); n.file_format = 'JPEG'; n.save(); bpy.data.images.remove(n); print(f'  MIRALA antes de publicar: {salida}')


def main():
    origen, destino = (Path(p).resolve() for p in sys.argv[1:3]); bpy.ops.wm.open_mainfile(filepath=str(origen), load_ui=False); completa()
    quitadas = [o.name for o in bpy.data.objects if o.type == 'EMPTY' and o.empty_display_type == 'IMAGE']
    for n in quitadas: bpy.data.objects.remove(bpy.data.objects[n])
    for c in bpy.data.cameras: quitadas += [f'fondo de {c.name}'] * len(c.background_images); c.background_images.clear(); c.show_background_images = False
    for t in list(bpy.data.texts): quitadas.append(f'texto {t.name}'); bpy.data.texts.remove(t)
    antes = len(bpy.data.user_map()); bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    for im in bpy.data.images: im.use_fake_user = False
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); print(f'Quitado: {quitadas or "ninguna referencia"}; datos sin usar: {antes - len(bpy.data.user_map())}')
    for s in bpy.data.scenes: s.render.filepath = '//fuera/'; print(f'  escena {s.name}: cuadros {s.frame_start}-{s.frame_end}, {s.render.resolution_x}x{s.render.resolution_y} al {s.render.resolution_percentage} %, {s.render.fps} por segundo, {s.render.engine}, {s.cycles.samples} muestras, limpieza de ruido {s.cycles.use_denoising}, transparente {s.render.film_transparent}, camara {s.camera.name if s.camera else "NINGUNA"}, compositor {bool(getattr(s, "compositing_node_group", None))}')
    bpy.ops.file.pack_all(); hoja(destino.with_suffix('.imagenes.jpg'))
    with tempfile.TemporaryDirectory() as d:
        t = Path(d) / 'x.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(t), compress=False, copy=True); b = t.read_bytes()
    hallado = {m.group().decode('latin1') for m in re.finditer(rb'[\w.+-]{2,}@[\w-]+\.[a-z]{2,}|/(?:Users|home|mnt)/[\w./ -]{3,80}|sk-[\w-]{16,}|gh[pousr]_\w{16,}|hf_\w{16,}|AIza[\w-]{20,}', b)}
    destino.parent.mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(destino), compress=True, copy=True)
    print(f'Correos, llaves o carpetas dentro del archivo: {sorted(hallado)[:20] or "ninguno"}\nListo: {destino} ({destino.stat().st_size / 1e6:.1f} MB{", DEMASIADO GRANDE para GitHub" if destino.stat().st_size > 95e6 else ""})')


if __name__ == '__main__': main()
