#!/usr/bin/env python3
"""Corre dentro de una funcion de Oracle: aparta pedazos de la cola de UN lanzamiento, los hace de uno en uno y los sube. Termina sola cuando ya no
queda nada, si frenan el lanzamiento, o antes de que Oracle la corte (cada llamada dura una hora como mucho).

    GRANJA_SUBIR=... GRANJA_LEER=... python3 funcion.py ETIQUETA SHA

La funcion ya trae Blender y numpy, no tiene git, solo escribe en /tmp, y lo que escribe ahi cuenta como memoria (3 GB para todo). Por eso baja nada
mas los archivos que hacen falta, tal como estaban en ese lanzamiento. Un pedazo que no le cabe lo anota en ETIQUETA/error/ y lo hace GitHub.
Solo para trabajos de Blender. Se lanzan muchas a la vez desde Cloud Shell: ver LEEME.md.
"""
import json, os, re, resource, shutil, subprocess, sys, threading, time, urllib.request, uuid
from pathlib import Path

EMPECE = time.time(); ETIQUETA, SHA = sys.argv[1:3]; REPO = 'alfredoxee4/granja-de-renders'; YO = f'funcion-{uuid.uuid4().hex[:8]}'
AQUI = Path(os.environ.setdefault('GRANJA_RAIZ', '/tmp/granja')); HILOS = os.environ.get('GRANJA_HILOS', '2'); FIN = EMPECE + 60 * float(os.environ.get('GRANJA_MINUTOS', 57))


def abrir(url):
    for i in range(6):
        try: return urllib.request.urlopen(url, timeout=60)
        except OSError as e:
            if getattr(e, 'code', 500) in (400, 404) or i == 5: raise
            time.sleep(2 ** i)


def bajar(ruta):
    """Un archivo del proyecto, tal como estaba al lanzar."""
    f = AQUI / ruta; f.parent.mkdir(parents=True, exist_ok=True)
    with abrir(f'{os.environ.get("GRANJA_ORIGEN") or f"https://raw.githubusercontent.com/{REPO}"}/{SHA}/{ruta}') as r, open(f, 'wb') as s: shutil.copyfileobj(r, s)
    return f


def cerrado():
    """Si ya se entrego o lo frenaron. La lista de ramas se puede leer sin tener git."""
    try:
        with abrir(os.environ.get('GRANJA_RAMAS') or f'https://github.com/{REPO}/info/refs?service=git-upload-pack') as r: ramas = set(re.findall(r'refs/heads/([\w./-]+)', r.read().decode('utf8', 'replace')))
    except OSError: return False
    return bool({f'parar/{ETIQUETA}', f'resultados/{ETIQUETA}'} & ramas)


def ya_esta(donde):
    try: return bool(nombres(donde))
    except OSError: return False


def hacer(k, pieza, trabajo):
    """Hace un pedazo y lo sube. Devuelve «listo», «fallo» o «nada» (otra lo termino antes, lo frenaron o se acabo la hora)."""
    fuera = AQUI / 'fuera'; shutil.rmtree(fuera, ignore_errors=True); fuera.mkdir(); donde = f'{ETIQUETA}/hecho/{k:04d}.tar'; t0 = time.time(); vuelta = 0
    env = {c: v for c, v in os.environ.items() if c not in ('GRANJA_SUBIR', 'GRANJA_LEER')}      # los enlaces no salen de este programa
    with open(fuera / 'log.txt', 'w+', errors='replace') as log:
        p = subprocess.Popen([sys.executable, 'granja/obrero.py', trabajo, '--solo', pieza, '--hilos', HILOS, '--equipo', 'cpu', '--maquina', f'oracle_{YO}_{k}', '--salida', str(fuera / 'f')], cwd=AQUI, env=env, stdout=log, stderr=subprocess.STDOUT)
        while p.poll() is None:
            time.sleep(1); vuelta += 1
            if time.time() > FIN + 90 or vuelta % 20 == 0 and ya_esta(donde) or vuelta % 60 == 0 and cerrado(): p.kill(); p.wait(); decir(pieza, 'soltado'); return 'nada'
        log.seek(0); texto = log.read()
    pico = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2 ** 20
    if p.returncode:
        motivo = 'no cupo en la memoria' if p.returncode == -9 else f'salida {p.returncode}'; decir(pieza, f'FALLO ({motivo}, pico {pico:.2f} GB)', texto[-300:])
        pedir(SUBIR + f'{ETIQUETA}/error/{k:04d}.txt', f'{YO}: {pieza}: {motivo}, pico {pico:.2f} GB\n{texto[-5000:]}'.encode()); return 'fallo'
    r = pedir(SUBIR + donde, empacar(fuera / 'f')); decir(pieza, f'listo en {time.time() - t0:.0f} s, pico {pico:.2f} GB', f'pero no se pudo subir ({r})' if isinstance(r, int) else ''); return 'fallo' if isinstance(r, int) else 'listo'


def main():
    L = json.loads(bajar('granja/LANZAR.json').read_text()); etiqueta = re.sub(r'[^\w-]', '', L['etiqueta'])
    if etiqueta != ETIQUETA: sys.exit(f'En {SHA[:8]} el lanzamiento es «{etiqueta}», no «{ETIQUETA}»')
    for x in ('granja/obrero.py', 'granja/plan.py', 'granja/oracle/ayudante.py'): bajar(x)
    trabajo = L['trabajo']; T = json.loads(bajar(trabajo).read_text())
    if T.get('tipo') == 'comando': sys.exit('Las funciones solo hacen trabajos de Blender')
    # La misma cuenta que hace GitHub, con el programa de ese lanzamiento: asi nadie repite ni se salta un cuadro
    c = dict(x.split('=', 1) for x in subprocess.run([sys.executable, 'granja/plan.py'], cwd=AQUI, capture_output=True, text=True, check=True).stdout.splitlines()); pedazos = json.loads(c['oracle'])
    bajar(str(Path(trabajo).with_name(T['archivo']))); sys.path.insert(0, str(AQUI / 'granja/oracle'))
    global SUBIR, decir, empacar, nombres, pedir
    from ayudante import SUBIR, decir, disponibles, empacar, nombres, pedir, tomar
    from obrero import procesador
    decir(f'{YO}: lista en {time.time() - EMPECE:.0f} s; {len(pedazos)} pedazos en la cola; {procesador()}')

    def reporte(t): pedir(SUBIR + f'vivas/{ETIQUETA}/{YO}', json.dumps(dict(maquina=YO, procesador=procesador(), hilos=int(HILOS), pedazos_a_la_vez=1, t=t)).encode())
    fin = threading.Event()

    def vida():
        while not fin.is_set(): reporte(time.time()); fin.wait(120)
    latido = threading.Thread(target=vida, daemon=True); latido.start(); tarda, fallos = [], 0
    while fallos < 2:      # si falla dos veces, el problema no es de un cuadro
        if time.time() + 1.4 * max(tarda, default=0) > FIN: decir('Se acaba la hora'); break
        if cerrado(): decir('Este lanzamiento ya termino'); break
        try: libres, _ = disponibles(ETIQUETA, len(pedazos)); k = next((k for k, vuelta in libres[:25] if tomar(ETIQUETA, f'{k:04d}{vuelta}', YO)), None)
        except OSError as e: decir('El deposito no contesta:', e); fallos += 1; continue
        if k is None:
            if libres: continue
            decir('Ya no queda nada que apartar'); break
        t0 = time.time(); r = hacer(k, pedazos[k], trabajo)
        if r == 'listo': tarda.append(time.time() - t0)
        fallos += r == 'fallo'
    fin.set(); latido.join(30); reporte(0)      # asi GitHub no espera por una que ya se fue
    decir(f'{YO}: {len(tarda)} pedazos' + (f' a {sum(tarda) / len(tarda):.0f} s cada uno' if tarda else ''))


if __name__ == '__main__': main()
