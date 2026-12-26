#!/usr/bin/env python3
"""Junta los pedazos que hizo cada maquina y comprueba que unan perfecto.

    python juntar.py faltan trabajo.json --cuadros fuera                 (escribe los que faltan o vienen rotos, listos para «obrero.py --solo»)
    python juntar.py unir trabajo.json --cuadros fuera --salida entrega --entrega ffv1,prores,cuadros
    python juntar.py comparar carpetaA carpetaB                          (los mismos cuadros hechos en dos maquinas: cuanto se diferencian)
    python juntar.py sacar escena.mov carpeta (vuelve a sacar los PNG de 16 bits con transparencia)

La entrega trae, por escena, <escena>.mov (FFV1 de 10 bits con transparencia, sin perdida) o <escena>_prores.mov (ProRes 4444),
mas muestra.mp4, hoja.jpg y resumen.json (que hizo cada maquina y los avisos).
"""
import argparse, collections, json, os, re, shutil, statistics, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from obrero import comprimir, escribir, huella, rango, solo, tareas

EXT = {'PNG': 'png', 'EXR': 'exr'}


def leer(ruta):
    """Cuadro en BGRA de 0 a 1, o None si viene roto."""
    if str(ruta).endswith('.exr'):      # luz lineal: aqui se le pone la curva sRGB solo para revisarlo y para la muestra
        import OpenEXR
        try: c = OpenEXR.File(str(ruta)).parts[0].channels; im = next(c[k] for k in ('RGBA', 'RGB') if k in c).pixels.astype('f4')
        except Exception: return None
        a = im[..., 3:] if im.shape[2] == 4 else np.ones((*im.shape[:2], 1), 'f4'); rgb = np.where(a > 0, im[..., :3] / np.maximum(a, 1e-6), 0)[..., ::-1]
        return np.dstack([np.where(rgb <= .0031308, 12.92 * rgb, 1.055 * np.maximum(rgb, 1e-9) ** (1 / 2.4) - .055), a])
    im = cv2.imread(str(ruta), cv2.IMREAD_UNCHANGED)
    if im is None or im.ndim != 3: return None
    im = im.astype('f4') / {'uint8': 255, 'uint16': 65535}.get(str(im.dtype), 1)
    return im if im.shape[2] == 4 else np.dstack([im, np.ones(im.shape[:2], 'f4')])


def mirar(ruta):
    """Lo que hace falta para revisar un cuadro sin volver a abrirlo: su medida, su luz total y una miniatura (16 veces mas chica, sobre gris)."""
    im = leer(ruta)
    if im is None or not np.isfinite(im).all(): return None
    luz = (im[..., :3] @ np.float32([.0722, .7152, .2126])) * im[..., 3]; mini = cv2.resize(luz + .42 * (1 - im[..., 3]), (im.shape[1] // 16, im.shape[0] // 16), interpolation=cv2.INTER_AREA)
    return dict(alto=im.shape[0], ancho=im.shape[1], luz=float(luz.mean()), mini=mini)


def repaso(T, carpeta, pedidos):
    """Mira todos los cuadros a la vez con todos los nucleos. Devuelve {(escena, cuadro): datos o None}"""
    ext = EXT[T.get('formato', 'PNG').upper()]; rutas = {t: carpeta / t[0] / f'c_{t[1]:04d}.{ext}' for t in pedidos}; hay = [t for t in pedidos if rutas[t].exists()]
    with ProcessPoolExecutor() as p: visto = dict(zip(hay, p.map(mirar, [rutas[t] for t in hay], chunksize=4)))
    medidas = collections.defaultdict(collections.Counter)      # cada escena puede tener su propio tamaño; dentro de una, todos los cuadros miden igual
    for t, v in visto.items():
        if v: medidas[t[0]][v['ancho'], v['alto']] += 1
    return rutas, {t: v if (v := visto.get(t)) and (v['ancho'], v['alto']) == medidas[t[0]].most_common(1)[0][0] else None for t in pedidos}


def registros(carpeta, rutas):
    """Quien hizo cada cuadro. Si dos maquinas hicieron el mismo, vale la que coincide con el archivo que quedo; si no coincide ninguna, el
    archivo cambio en el camino. Devuelve ({(escena, cuadro): ficha}, [los que cambiaron])"""
    todos = collections.defaultdict(list)
    for j in sorted((carpeta / '_registro').glob('*.jsonl')):
        for l in j.read_text().splitlines(): d = json.loads(l); todos[(d['escena'], d['cuadro'])].append(d)
    hechos = [t for t in rutas if t in todos and rutas[t].exists()]
    with ThreadPoolExecutor(os.cpu_count()) as p: huellas = dict(zip(hechos, p.map(huella, [rutas[t] for t in hechos])))
    r = {t: next((d for d in todos[t] if d['sha256'] == huellas[t]), None) for t in hechos}
    return {t: d or todos[t][-1] for t, d in r.items()}, [t for t in hechos if not r[t]]


def saltos(visto, reg):
    """Busca parpadeos: cuadros cuya luz total se sale del promedio de sus dos vecinos, o con una zona que cambia solo en ese cuadro (el de antes
    y el de despues son iguales ahi; asi lo que se mueve no cuenta). Tambien dice si todos los cuadros de un mismo procesador salen mas claros
    o mas oscuros que sus vecinos: eso seria una maquina que no da la misma imagen."""
    datos, grupo = [], collections.defaultdict(list)
    for (e, f), v in visto.items():
        a, b = visto.get((e, f - 1)), visto.get((e, f + 1))
        if not (v and a and b): continue
        d = (v['luz'] - (a['luz'] + b['luz']) / 2) / max(v['luz'], a['luz'], b['luz'], .004)
        zona = float(((np.abs(v['mini'] - (a['mini'] + b['mini']) / 2) > .03) & (np.abs(a['mini'] - b['mini']) < .01)).mean())
        grupo[reg.get((e, f), {}).get('equipo', '?')].append(d); datos.append((e, f, d, zona))
    todos = sorted(abs(d) for _, _, d, _ in datos); limite = max(.006, 8 * todos[len(todos) // 2]) if todos else 0
    return ([dict(escena=e, cuadro=f, salto_de_luz=round(100 * d, 2), zona_que_parpadea=round(100 * z, 2)) for e, f, d, z in datos if abs(d) > limite or z > .01],
            {k: dict(cuadros=len(v), desvio_medio=round(100 * statistics.fmean(v), 4)) for k, v in grupo.items()})


def quietos(visto):
    """Cuadros identicos al anterior, por escena. Es normal si en ese momento no se mueve nada; si son casi todos, la animacion salio congelada."""
    r = collections.defaultdict(list)
    for (e, f), v in visto.items():
        a = visto.get((e, f - 1))
        if v and a and v['luz'] == a['luz'] and np.array_equal(v['mini'], a['mini']): r[e].append(f)
    return r


def ffmpeg():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()


def rellenar(im):
    """Extiende el color unos pixeles hacia lo transparente: asi, al comprimir, el borde no se oscurece."""
    c, a = im[..., :3], im[..., 3]; hecho = (a > .004).astype('f4')
    if hecho.all(): return im
    for lado in (3, 9, 25):
        s = cv2.blur(hecho, (lado, lado)); m = cv2.blur(c * hecho[..., None], (lado, lado)) / np.maximum(s, 1e-6)[..., None]
        nuevo = (hecho == 0) & (s > 1e-4); c = np.where(nuevo[..., None], m, c); hecho = np.where(nuevo, 1, hecho).astype('f4')
    return np.dstack([c, a])


def encajar(im, h, w):
    """Un cuadro (sobre gris) dentro de otro tamaño, sin estirarlo: para la muestra y la hoja cuando las escenas miden distinto."""
    if im.shape[:2] == (h, w): return im
    k = min(h / im.shape[0], w / im.shape[1]); m = cv2.resize(im, (round(im.shape[1] * k), round(im.shape[0] * k)), interpolation=cv2.INTER_AREA); r = np.full((h, w, 3), .42, 'f4'); y, x = (h - m.shape[0]) // 2, (w - m.shape[1]) // 2
    r[y:y + m.shape[0], x:x + m.shape[1]] = m; return r


def video(rutas, salida, fps, tipo):
    """Cuadros seguidos -> un video. ffv1 y prores guardan la transparencia; la muestra va sobre gris."""
    h, w = leer(rutas[0]).shape[:2]; alfa = 'a' if tipo != 'muestra' and cv2.imread(str(rutas[0]), cv2.IMREAD_UNCHANGED).shape[2] == 4 else ''; bt = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']
    fmt = {'ffv1': ['-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv' + alfa + '444p10le', '-c:v', 'ffv1', '-level', '3', '-coder', '2', '-context', '1', '-g', '1', '-slices', '16', '-slicecrc', '1'],
           'prores': ['-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv' + alfa + '444p10le', '-c:v', 'prores_ks', '-profile:v', '4', '-alpha_bits', '16' if alfa else '0', '-qscale:v', '4', '-vendor', 'apl0'],
           'muestra': ['-vf', 'scale=720:-2:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '21', '-preset', 'veryfast', '-movflags', '+faststart']}[tipo]
    p = subprocess.Popen([ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24' if tipo == 'muestra' else 'bgra64le', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', *fmt, *bt, str(salida)], stdin=subprocess.PIPE)

    def uno(r):
        im = leer(r)
        if tipo == 'muestra': return np.uint8(np.clip(encajar(im[..., :3] * im[..., 3:] + .42 * (1 - im[..., 3:]), h, w), 0, 1) * 255 + .5).tobytes()
        return np.uint16(np.clip(rellenar(im), 0, 1) * 65535 + .5).tobytes()
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for i in range(0, len(rutas), 32):
            for b in pool.map(uno, rutas[i:i + 32]): p.stdin.write(b)
    p.stdin.close()
    if p.wait(): sys.exit(f'ffmpeg no pudo hacer {salida}')


def hoja(rutas, salida, n=12):
    ims = []; h, w = leer(rutas[0]).shape[:2]; h = round(360 * h / w)
    for r in [rutas[int((i + .5) * len(rutas) / min(n, len(rutas)))] for i in range(min(n, len(rutas)))]:
        im = leer(r); im = encajar(im[..., :3] * im[..., 3:] + .42 * (1 - im[..., 3:]), h, 360)
        im = np.uint8(np.clip(im, 0, 1) * 255); cv2.putText(im, f'{r.parent.name} {r.stem[2:]}', (8, 22), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); ims.append(im)
    while len(ims) % 6 and len(ims) > 6: ims.append(np.zeros_like(ims[0]))
    filas = [np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]; cv2.imwrite(str(salida), np.vstack(filas), [cv2.IMWRITE_JPEG_QUALITY, 88])


def unir(T, carpeta, pedidos, salida, entrega, fps):
    salida.mkdir(parents=True, exist_ok=True); rutas, visto = repaso(T, carpeta, pedidos); reg, distintos = registros(carpeta, rutas); faltan = [t for t in pedidos if not visto[t]]
    if faltan and entrega == 'nada': print('Sin hacer: ' + escribir(faltan) + '\n'); pedidos = [t for t in pedidos if visto[t]]; rutas, visto = [{t: d[t] for t in pedidos} for d in (rutas, visto)]
    elif faltan: sys.exit('Faltan cuadros: ' + escribir(faltan))
    if not pedidos: return print('No hay ningun cuadro')
    raros, equipos = saltos(visto, reg); iguales = quietos(visto); largo = collections.Counter(e for e, _ in pedidos); congeladas = [e for e, fs in iguales.items() if len(fs) > .8 * (largo[e] - 1)]; maq = collections.defaultdict(list)
    for t in pedidos:
        if t in reg: maq[re.sub(r'^(oracle_.+)_\d+$', r'\1', reg[t]['maquina'])].append(reg[t])      # las de Oracle firman tambien con el numero del pedazo
    tabla = [dict(maquina=m, equipo=v[0]['equipo'], nucleos=v[0]['nucleos'], cuadros=len(v), segundos_por_cuadro=round(statistics.median(d['segundos'] for d in v), 1), total_min=round(sum(d['segundos'] for d in v) / 60, 1)) for m, v in sorted(maq.items(), key=lambda x: (len(x[0]), x[0]))]
    horas = [d['hora'] for d in reg.values()]; ini = min((d['hora'] - d['segundos'] for d in reg.values()), default=0)
    res = dict(trabajo=T['nombre'], cuadros=len(pedidos), maquinas=len(tabla), minutos_de_reloj=round((max(horas, default=0) - ini) / 60, 1), minutos_en_una_sola=round(sum(d['segundos'] for d in reg.values()) / 60, 1),
               cambiados_en_el_camino=[f'{e}:{f}' for e, f in distintos], posibles_parpadeos=raros, iguales_al_anterior={e: comprimir(fs) for e, fs in iguales.items()}, congeladas=congeladas, por_procesador=equipos, tabla=tabla)
    escenas = collections.OrderedDict()
    for t in pedidos: escenas.setdefault(t[0], []).append(t)
    if EXT[T.get('formato', 'PNG').upper()] == 'exr' and set(entrega.split(',')) & {'ffv1', 'prores'}: entrega = 'cuadros'; print('Los EXR guardan mas luz de la que cabe en un video: se entregan los cuadros tal cual.\n')
    res['escenas'] = {e: comprimir(f for _, f in ts) for e, ts in escenas.items()}
    for que in [q for q in entrega.split(',') if q in ('ffv1', 'prores')]:
        for e, ts in escenas.items(): video([rutas[t] for t in ts], salida / f'{e}{"_prores" if que == "prores" else ""}.mov', fps, que)
    if 'cuadros' in entrega:
        for t in pedidos: (salida / t[0]).mkdir(exist_ok=True); shutil.copy2(rutas[t], salida / t[0] / rutas[t].name)
    if len(pedidos) > 1: video([rutas[t] for t in pedidos], salida / 'muestra.mp4', fps, 'muestra')
    hoja([rutas[t] for t in pedidos], salida / 'hoja.jpg'); (salida / 'resumen.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f'## {T["nombre"]}: {len(pedidos)} cuadros con {len(tabla)} maquinas\n\n{res["minutos_de_reloj"]} minutos de reloj; en una sola habrian sido {res["minutos_en_una_sola"]} minutos.\n')
    print('| Maquina | Procesador | Nucleos | Cuadros | Segundos por cuadro | Minutos |\n|---|---|---|---|---|---|'); [print(f'| {m["maquina"]} | {m["equipo"]} | {m["nucleos"]} | {m["cuadros"]} | {m["segundos_por_cuadro"]} | {m["total_min"]} |') for m in tabla]
    if congeladas: print(f'\nOJO: {", ".join(congeladas)} casi no se mueve: revisar si la animacion salio congelada')
    print(f'\nArchivos cambiados en el camino: {len(distintos)}. Posibles parpadeos: {len(raros)} {raros[:12]}\n\nDesvio de luz por procesador (en %): {equipos}')


def comparar(A, B):
    peor = []
    for r in sorted(p for p in Path(A).rglob('c_*.*') if (Path(B) / p.relative_to(A)).exists()):
        a, b = leer(r), leer(Path(B) / r.relative_to(A)); a[..., :3] *= a[..., 3:]; b[..., :3] *= b[..., 3:]; d = np.abs(a - b); m = float(np.mean(d ** 2)); peor.append(float(d.max()) * 255)
        print(f'{r.relative_to(A)}: {"IDENTICOS" if m == 0 else f"PSNR {10 * np.log10(1 / m):.1f} dB"}, diferencia mas grande {d.max() * 255:.2f} de 255, pixeles que cambian mas de 1: {100 * float((d.max(2) * 255 > 1).mean()):.3f} %, luz {100 * (float(b[..., :3].mean()) / max(float(a[..., :3].mean()), 1e-9) - 1):+.4f} %')
    if not peor: sys.exit('No hay cuadros en comun')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A = ap.add_argument
    A('orden', choices=('faltan', 'unir', 'comparar', 'sacar')); A('uno'); A('dos', nargs='?'); A('--cuadros', default='fuera'); A('--solo', default=''); A('--salida', default='entrega'); A('--entrega', default='ffv1'); a = ap.parse_args()
    if a.orden == 'comparar': return comparar(a.uno, a.dos)
    if a.orden == 'sacar':
        d = Path(a.dos); d.mkdir(parents=True, exist_ok=True); n = rango(json.loads((Path(a.uno).parent / 'resumen.json').read_text())['escenas'][Path(a.uno).stem])
        subprocess.run([ffmpeg(), '-v', 'error', '-y', '-i', a.uno, '-vf', 'scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=rgba64be', '-start_number', '0', str(d / 't_%05d.png')], check=True)
        for i, f in enumerate(n): os.replace(d / f't_{i:05d}.png', d / f'c_{f:04d}.png')
        return print(f'{len(n)} cuadros en {d}')
    T = json.loads(Path(a.uno).read_text()); pedidos = solo(a.solo) if a.solo else tareas(T); carpeta = Path(a.cuadros)
    if a.orden == 'faltan':
        # Por la salida normal va SOLO la lista: los avisos de las librerias se mandan a la de errores
        salida = os.dup(1); os.dup2(2, 1); visto = repaso(T, carpeta, pedidos)[1]; os.write(salida, (escribir([t for t in pedidos if not visto[t]]) + '\n').encode()); return
    unir(T, carpeta, pedidos, Path(a.salida), a.entrega, T.get('fps', 60))


if __name__ == '__main__': main()
