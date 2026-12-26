#!/usr/bin/env python3
"""Obrero de la granja: renderiza en ESTA maquina los cuadros que le tocan de un trabajo (de Blender o de cualquier programa).

    python obrero.py trabajo.json --parte 0 --de 40 --salida fuera
    python obrero.py trabajo.json --solo "01_chasis:12-20,33;04_ruedas:7" --salida fuera
    python obrero.py trabajo.json --medir 3 --salida fuera            (cuanto tarda esta maquina)

Cada cuadro sale entero como <salida>/<escena>/c_0001.<ext> (primero con otro nombre, y al terminar se le pone el bueno,
asi nunca queda uno a medias). Si se corta y se vuelve a lanzar, salta los que ya estan. Ver LEEME.md.
"""
import argparse, hashlib, json, os, platform, re, socket, sys, time
from pathlib import Path


def rango(texto):
    """'1-5,9' -> [1, 2, 3, 4, 5, 9]"""
    lista = []
    for q in str(texto).replace(' ', '').split(','):
        if not q: continue
        m = re.fullmatch(r'(-?\d+)-(-?\d+)', q)
        lista += range(int(m[1]), int(m[2]) + 1) if m else [int(q)]
    return lista


def tareas(trabajo):
    """Todos los cuadros del trabajo en orden: [(escena, cuadro), ...]"""
    return [(e['escena'], f) for e in trabajo['escenas'] for f in rango(e['cuadros'])]


def duenos(cuantos, pesos):
    """A que maquina le toca cada uno de los cuadros. Con pesos [4, 1, 1] la primera recibe cuatro veces mas que cada una de las otras."""
    import heapq
    lleva, cola, r = [0] * len(pesos), [(1 / p, k) for k, p in enumerate(pesos)], []; heapq.heapify(cola)
    for _ in range(cuantos): _, k = heapq.heappop(cola); lleva[k] += 1; r.append(k); heapq.heappush(cola, ((lleva[k] + 1) / pesos[k], k))
    return r


def repartir(lista, parte, de, pesos=None, seguidos=False):
    """Los cuadros que le tocan a una maquina. Van salteados (1, 41, 81...), para que los pesados y los livianos queden parejos.
    Con seguidos, cada una recibe un tramo corrido (para programas que necesitan los cuadros en orden)."""
    if not (pesos or seguidos): return lista[parte::de]
    d = duenos(len(lista), pesos or [1] * de)
    return [t for t, k in zip(lista, sorted(d) if seguidos else d) if k == parte]


def comprimir(lista):
    """[1, 2, 3, 9] -> '1-3,9'"""
    s = []
    for f in sorted(lista):
        if s and f == s[-1][1] + 1: s[-1][1] = f
        else: s.append([f, f])
    return ','.join(f'{a}-{b}' if a != b else str(a) for a, b in s)


def solo(texto):
    return [(e.strip(), f) for g in texto.split(';') if g.strip() for e, r in [g.rsplit(':', 1)] for f in rango(r)]


def escribir(lista):
    """Lo contrario de solo: [('a', 1), ('a', 2), ('b', 7)] -> 'a:1-2;b:7'"""
    return ';'.join(f'{e}:{comprimir(f for s, f in lista if s == e)}' for e in dict.fromkeys(e for e, _ in lista))


def tarjeta(cual):
    """Enciende la tarjeta grafica si hay. Devuelve el nombre de lo que se usa."""
    import bpy
    if cual == 'cpu': return None
    pref = bpy.context.preferences.addons['cycles'].preferences
    for tipo in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
        try: pref.compute_device_type = tipo; disp = pref.get_devices_for_type(tipo)
        except (TypeError, AttributeError, RuntimeError): continue
        disp = [d for d in disp if d.type == tipo]
        if disp:
            for d in pref.devices: d.use = d.type == tipo
            return f'{tipo}: ' + ', '.join(d.name for d in disp)
    if cual == 'gpu': sys.exit('Esta maquina no tiene tarjeta grafica que Blender pueda usar')
    return None


def completa():
    """Una escena que busca archivos de otra computadora saldria distinta aqui. Lo que es de Blender (por ejemplo el suavizado por
    angulo) se vuelve a enlazar con el de esta maquina; si falta algo mas, se detiene en vez de renderizar mal."""
    import bpy
    falta, propios = [], Path(bpy.utils.system_resource('DATAFILES')); existe = lambda r: Path(bpy.path.abspath(r)).exists()
    for l in bpy.data.libraries:
        if existe(l.filepath): continue
        partes = Path(bpy.path.abspath(l.filepath)).parts; aqui = propios.joinpath(*partes[partes.index('datafiles') + 1:]) if 'datafiles' in partes else None
        if aqui and aqui.exists(): l.filepath = str(aqui); l.reload(); print(f'Enlazado con el de esta maquina: {aqui.name}', flush=True)
        else: falta.append(l.filepath)
    falta += [i.filepath for i in bpy.data.images if i.source in ('FILE', 'SEQUENCE', 'MOVIE') and i.users and not i.packed_file and i.filepath and not existe(i.filepath)]
    falta += [f.filepath for f in bpy.data.fonts if f.filepath != '<builtin>' and not f.packed_file and not existe(f.filepath)]
    if falta: sys.exit('A la escena le faltan archivos: ' + ', '.join(falta) + '. Empacalos dentro del .blend con bpy.ops.file.pack_all()')


def procesador():
    try: return next(l.split(':')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name'))
    except (OSError, StopIteration): return platform.processor() or platform.machine()


def huella(ruta):
    """Huella digital del archivo. La carpeta compartida de Claude le agrega a cada PNG un sello de procedencia (el trozo caBX, de C2PA) sin
    tocar la imagen: ese trozo no cuenta, asi la huella solo cambia si cambio el cuadro."""
    b = Path(ruta).read_bytes()
    if b[:8] == b'\x89PNG\r\n\x1a\n' and b'caBX' in b[:65536]:
        i, limpio = 8, [b[:8]]
        while i + 8 <= len(b):
            fin = i + 12 + int.from_bytes(b[i:i + 4], 'big')
            if b[i + 4:i + 8] != b'caBX': limpio.append(b[i:fin])
            i = fin
        b = b''.join(limpio)
    return hashlib.sha256(b).hexdigest()


def vigilar_freno():
    """«granja/parar.sh ETIQUETA» crea la rama parar/ETIQUETA. Al verla, esta maquina se suelta en segundos en vez de terminar un trabajo que
    ya no hace falta. GRANJA_FRENO trae el repositorio y la rama: «https://github.com/DUENO/REPO refs/heads/parar/ETIQUETA»."""
    import subprocess, threading
    donde = os.environ.get('GRANJA_FRENO', '').split()
    if len(donde) != 2: return

    def mirar():
        while True:
            try: hay = subprocess.run(['git', 'ls-remote', '--exit-code', *donde], capture_output=True, timeout=20).returncode == 0
            except (OSError, subprocess.SubprocessError): hay = False
            if hay: print('Frenado: este lanzamiento ya no hace falta', flush=True); os._exit(0)
            time.sleep(15)
    threading.Thread(target=mirar, daemon=True).start()


def con_comando(T, carpeta, faltan, sal, ficha, diario, ext):
    """Trabajos que no son de Blender ("tipo": "comando"). La orden recibe la lista de cuadros y deja c_0001.png, c_0002.png... en {salida}.
    Huecos que se llenan solos: {python} {escena} {cuadros} (1-5,9) {desde} {hasta} {salida}"""
    import shutil, subprocess
    for esc in dict.fromkeys(e for e, _ in faltan):
        fs = sorted(f for e, f in faltan if e == esc); tmp = sal / f'_{ficha["maquina"]}_{esc}'; tmp.mkdir(exist_ok=True); t0 = time.time()
        subprocess.run([x.format(python=sys.executable, escena=esc, cuadros=comprimir(fs), desde=fs[0], hasta=fs[-1], salida=tmp) for x in T['comando']], cwd=carpeta, check=True)
        cada = (time.time() - t0) / len(fs); (sal / esc).mkdir(exist_ok=True)
        for f in fs:
            r = tmp / f'c_{f:04d}.{ext}'
            if not r.exists(): sys.exit(f'La orden termino pero no hizo el cuadro {esc}:{f}')
            fin = sal / esc / r.name; os.replace(r, fin); diario.write(json.dumps(dict(ficha, escena=esc, cuadro=f, segundos=round(cada, 3), sha256=huella(fin), hora=round(time.time()))) + '\n')
        diario.flush(); shutil.rmtree(tmp); print(f'{esc}: {len(fs)} cuadros a {cada:.2f} s cada uno', flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A = ap.add_argument
    A('trabajo'); A('--salida', required=True); A('--parte', type=int, default=0); A('--de', type=int, default=1); A('--pesos', default='', help='velocidad de cada maquina, por ejemplo 4,1,1')
    A('--solo', default='', help='cuadros sueltos: "escena:1-5,9;otra:3"'); A('--medir', type=int, default=0, help='renderiza solo N cuadros repartidos por el trabajo y dice cuanto tarda')
    A('--equipo', choices=('auto', 'cpu', 'gpu'), default='auto'); A('--hilos', type=int, default=0); A('--minutos', type=float, default=0, help='se detiene solo antes de este tiempo'); A('--maquina', default=''); A('--rehacer', action='store_true'); A('--vistos', default='', help='carpeta compartida: se salta los cuadros que otra maquina ya dejo ahi')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else None)
    ini = time.time(); tj = Path(a.trabajo).resolve(); T = json.loads(tj.read_text()); sal = Path(a.salida).resolve(); sal.mkdir(parents=True, exist_ok=True)
    yo = re.sub(r'[^\w.-]', '_', a.maquina or f'{socket.gethostname()}_{a.parte}'); ext = {'PNG': 'png', 'EXR': 'exr'}[T.get('formato', 'PNG').upper()]
    todas = tareas(T); mias = repartir(solo(a.solo) if a.solo else todas, a.parte, a.de, [float(p) for p in a.pesos.split(',')] if a.pesos else None, bool(T.get('seguidos')))
    if a.medir: n = min(a.medir, len(todas)); mias = [todas[int((i + .5) * len(todas) / n)] for i in range(n)]
    ruta = lambda t: sal / t[0] / f'c_{t[1]:04d}.{ext}'; faltan = [t for t in mias if a.rehacer or not ruta(t).exists()]
    print(f'{yo}: me tocan {len(mias)} cuadros y me faltan {len(faltan)}', flush=True)
    if not faltan: return
    vigilar_freno(); reg = sal / '_registro'; reg.mkdir(exist_ok=True); diario = open(reg / f'{yo}.jsonl', 'a'); nucleos = len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else os.cpu_count()
    if T.get('tipo') == 'comando': return con_comando(T, tj.parent, faltan, sal, dict(maquina=yo, equipo=procesador(), nucleos=nucleos), diario, ext)
    import bpy
    archivo = tj.parent / T['archivo']; bpy.ops.wm.open_mainfile(filepath=str(archivo), load_ui=False)
    if T.get('blender') and not bpy.app.version_string.startswith(T['blender']): sys.exit(f'Este trabajo es para Blender {T["blender"]} y aqui hay {bpy.app.version_string}: los cuadros no unirian igual')
    completa(); gpu = tarjeta(a.equipo)
    ficha = dict(maquina=yo, equipo=gpu or procesador(), nucleos=nucleos, blender=bpy.app.version_string, archivo=huella(archivo)[:16])
    print(json.dumps(ficha, ensure_ascii=False), flush=True); listas, seg = set(), []
    # Primero todos los cuadros de una escena y luego los de la siguiente: asi Blender guarda en memoria lo que no cambia. Si es un solo
    # cuadro no la guarda: sale igual y gasta menos memoria, que en una funcion de Oracle son 3 GB para todo
    orden = {e['escena']: i for i, e in enumerate(T['escenas'])}
    for k, (esc, f) in enumerate(sorted(faltan, key=lambda t: (orden.get(t[0], 99), t[1]))):
        media = sorted(seg)[len(seg) // 2] if seg else 0
        if a.minutos and time.time() - ini + 1.6 * media > a.minutos * 60: print(f'Se acaba el tiempo: quedan {len(faltan) - k} cuadros sin hacer', flush=True); break
        if esc not in bpy.data.scenes: sys.exit(f'No existe la escena «{esc}». Hay: {", ".join(s.name for s in bpy.data.scenes)}')
        sc = bpy.data.scenes[esc]; r = sc.render
        # Al renderizar, Blender le pone a la escena el cuadro de la escena ACTIVA: si no es la misma, todos los cuadros salen iguales
        if bpy.context.window and bpy.context.window.scene != sc: bpy.context.window.scene = sc
        if esc not in listas:
            listas.add(esc); r.engine = 'CYCLES'; r.use_persistent_data = len(faltan) > 1; r.use_file_extension = False; r.use_overwrite = True; r.use_compositing = bool(T.get('compositor', False)); r.use_sequencer = False
            if T.get('ancho'): r.resolution_x, r.resolution_y, r.resolution_percentage = T['ancho'], T['alto'], 100
            c = sc.cycles; c.device = 'GPU' if gpu else 'CPU'; c.seed = T.get('semilla', c.seed); c.use_animated_seed = False
            if T.get('muestras'): c.samples = T['muestras']
            if c.use_denoising: c.denoising_use_gpu = False      # el mismo limpiador de ruido en todas las maquinas
            if a.hilos: r.threads_mode, r.threads = 'FIXED', a.hilos
            i = r.image_settings
            if hasattr(i, 'media_type'): i.media_type = 'IMAGE'
            if ext == 'png': i.file_format, i.color_mode, i.color_depth, i.compression = 'PNG', 'RGBA', str(T.get('bits', 16)), 15
            else: i.file_format, i.color_mode, i.color_depth, i.exr_codec, i.quality = "OPEN_EXR", "RGBA", "16", "DWAB", 97
        if a.vistos and (Path(a.vistos) / esc / f'c_{f:04d}.{ext}').exists(): print(f'{esc} {f}: ya lo hizo otra maquina', flush=True); continue
        t0 = time.time(); fin = ruta((esc, f)); fin.parent.mkdir(exist_ok=True); tmp = fin.with_name(f'_{yo}_{fin.name}')
        sc.frame_set(f); r.filepath = str(tmp); bpy.ops.render.render(write_still=True, scene=esc)
        if sc.frame_current != f: tmp.unlink(missing_ok=True); sys.exit(f'«{esc}» salio en el cuadro {sc.frame_current} y se pidio el {f}: la animacion estaria congelada')
        os.replace(tmp, fin); seg.append(time.time() - t0)
        diario.write(json.dumps(dict(ficha, escena=esc, cuadro=f, segundos=round(seg[-1], 2), sha256=huella(fin), hora=round(time.time()))) + '\n'); diario.flush()
        print(f'{esc} {f}: {seg[-1]:.1f} s ({k + 1}/{len(faltan)})', flush=True)
    if seg:
        resto = seg[1:] or seg; m = sum(resto) / len(resto)
        print(f'LISTO {yo}: {len(seg)} cuadros en {time.time() - ini:.0f} s. El primero {seg[0]:.1f} s; los demas {m:.1f} s cada uno. El trabajo entero ({len(todas)} cuadros) serian {m * len(todas) / 60:.0f} min en esta sola maquina', flush=True)


if __name__ == '__main__': main()
