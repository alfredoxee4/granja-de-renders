#!/usr/bin/env python3
"""Ayudante de la granja en una maquina de Oracle. Mira el proyecto publico, toma pedazos de la cola, los renderiza y los sube al deposito.
Lo deja corriendo granja/oracle/instalar.sh (servicio «granja»). Una maquina grande hace varios pedazos a la vez, de 4 hilos cada uno.
Las funciones de Oracle usan la misma cola con funcion.py, que toma de aqui como se piden, se apartan y se listan las cosas.

En el deposito:  ETIQUETA/tomado/0012  (quien lo tiene)   ETIQUETA/hecho/0012.tar  (los cuadros)   ETIQUETA/error/0012.txt
Cuando ya no quedan pedazos libres, las que terminaron repiten los que otras tienen a medias (tomado/0012-2): asi una maquina lenta, o una que se
apago, no hace esperar a todas. Gana la que lo suba primero y la otra lo suelta.
"""
import hashlib, io, json, os, random, re, shutil, socket, subprocess, sys, tarfile, threading, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

RAIZ = Path(os.environ.get('GRANJA_RAIZ', '/opt/granja')); REPO = RAIZ / 'repo'; YO = re.sub(r'[^\w-]', '-', os.environ.get('GRANJA_NOMBRE') or socket.gethostname()); HILOS = int(os.environ.get('GRANJA_HILOS', 4))
SUBIR, LEER = (os.environ[k].rstrip('/') + '/' for k in ('GRANJA_SUBIR', 'GRANJA_LEER'))
candado = threading.Lock(); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def decir(*t): print(time.strftime('%H:%M:%S'), *t, flush=True)


def git(*a): return subprocess.run(['git', '-C', str(REPO), *a], capture_output=True, text=True, check=True, timeout=180).stdout.strip()


def pedir(url, datos=None, **cabezas):
    """GET o PUT, con reintentos si la red falla. Devuelve los bytes, o el numero de error si el deposito dice que no."""
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=datos, method='GET' if datos is None else 'PUT', headers=cabezas), timeout=300) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429: return e.code
        except OSError: pass
        time.sleep(min(30, 2 ** i))
    return 599


def nombres(prefijo):
    """Todo lo que hay en el deposito que empieza asi."""
    lista, desde = [], ''
    while desde is not None:
        r = pedir(LEER + '?' + urllib.parse.urlencode({'prefix': prefijo, 'limit': 1000, **({'start': desde} if desde else {})}))
        if isinstance(r, int): raise OSError(f'el deposito contesto {r} al pedir la lista')
        d = json.loads(r); lista += [o['name'] for o in d['objects']]; desde = d.get('nextStartWith')
    return lista


def tomar(etiqueta, pedazo, quien):
    """Aparta un pedazo. Solo lo logra el primero que lo pide; la segunda lectura cubre el caso de que dos lo pidan a la vez."""
    donde = f'{etiqueta}/tomado/{pedazo}'
    if isinstance(pedir(SUBIR + donde, quien.encode(), **{'If-None-Match': '*'}), int): return False
    time.sleep(.6); return pedir(LEER + donde) == quien.encode()


def disponibles(etiqueta, cuantos):
    """Los pedazos que se pueden apartar ahora, y cuantos faltan por hacer. Los que alguien intento y no pudo (error/) son para GitHub."""
    hay = nombres(etiqueta + '/'); de = lambda c: {n.rsplit('/', 1)[1].split('.')[0] for n in hay if f'/{c}/' in n}
    tomados, cerrados = de('tomado'), de('hecho') | de('error'); quedan = [k for k in range(cuantos) if f'{k:04d}' not in cerrados]
    libres = [(k, '') for k in quedan if f'{k:04d}' not in tomados] or [(k, '-2') for k in quedan if f'{k:04d}-2' not in tomados]
    # Cada una empieza por un sitio distinto de la cola, para no pelearse por el mismo pedazo
    random.shuffle(libres); return libres, len(quedan)


def empacar(carpeta):
    """Los cuadros de una carpeta (y quien hizo cada uno) en un solo archivo, listo para subir."""
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode='w') as t: [t.add(x, x.relative_to(carpeta)) for x in sorted(carpeta.rglob('*')) if x.is_file()]
    return b.getvalue()


def entorno(T):
    """El Python con el Blender (o los paquetes) que pide el trabajo. El primero que lo necesita lo instala y los demas esperan."""
    paquetes = sorted(([f'bpy=={T["blender"]}'] if T.get('tipo') != 'comando' else []) + T.get('paquetes', [])); libs = ' '.join(T.get('librerias', []))
    v = RAIZ / ('v-' + hashlib.sha256(json.dumps([paquetes, libs]).encode()).hexdigest()[:10])
    with candado:
        if not (v / 'listo').exists():
            subprocess.run(['bash', str(REPO / 'granja/preparar.sh'), ' '.join(paquetes), libs, str(v)], check=True, stdout=subprocess.DEVNULL, timeout=900); (v / 'listo').touch()
    return v / 'bin/python'


def carpeta(etiqueta, sha):
    """El proyecto tal como estaba al lanzar ese trabajo."""
    d = RAIZ / 'trabajos' / f'{etiqueta}-{sha[:8]}'
    with candado:
        if not d.exists(): git('worktree', 'add', '-f', '--detach', str(d), sha)
    return d


class Cola:
    """Los lanzamientos recientes que piden Oracle, el mas nuevo primero."""
    def __init__(self): self.sha = ''; self.lanzamientos = []; self.acabados = set(); self.programa = Path(__file__).read_bytes(); self.cambio = False

    def refrescar(self):
        ramas = dict(reversed(l.split('\t')) for l in git('ls-remote', 'origin', 'refs/heads/main', 'refs/heads/parar/*', 'refs/heads/resultados/*').splitlines())
        # Los frenados y los que ya se entregaron no se tocan
        self.acabados |= {r.rsplit('/', 1)[1] for r in ramas if r != 'refs/heads/main'}
        if ramas['refs/heads/main'] == self.sha: return
        git('fetch', '-q', 'origin', 'main'); git('reset', '-q', '--hard', 'origin/main'); lista = []
        # Si cambio este programa, se termina lo que hay en las manos y el servicio arranca con el nuevo
        self.cambio = Path(__file__).read_bytes() != self.programa
        for sha in git('log', '-15', '--since=8.hours', '--format=%H', 'origin/main', '--', 'granja/LANZAR.json').split():
            L = json.loads(git('show', f'{sha}:granja/LANZAR.json')); etiqueta = re.sub(r'[^\w-]', '', L['etiqueta'])
            if not L.get('oracle') or etiqueta in self.acabados: continue
            # La misma cuenta que hace GitHub, con el programa de ese dia: asi nadie repite ni se salta un cuadro
            d = carpeta(etiqueta, sha); r = subprocess.run([sys.executable, 'granja/plan.py'], cwd=d, capture_output=True, text=True)
            if r.returncode: decir(etiqueta, 'no se pudo leer:', r.stderr[-200:]); continue
            c = dict(x.split('=', 1) for x in r.stdout.splitlines()); T = json.loads((d / c['trabajo']).read_text()); lista.append(dict(etiqueta=etiqueta, carpeta=d, trabajo=c['trabajo'], python=entorno(T), pedazos=json.loads(c['oracle'])))
        self.lanzamientos = lista; self.sha = ramas['refs/heads/main']

    def siguiente(self, quien):
        """Un pedazo ya apartado, o None si no hay nada que hacer."""
        for l in self.lanzamientos:
            if l['etiqueta'] in self.acabados: continue
            libres, quedan = disponibles(l['etiqueta'], len(l['pedazos']))
            if not quedan: self.acabados.add(l['etiqueta']); continue
            for k, vuelta in libres:
                if tomar(l['etiqueta'], f'{k:04d}{vuelta}', quien): return l, k
        return None


def hacer(l, k, quien):
    """Renderiza un pedazo y lo sube en un solo archivo."""
    donde = f'{l["etiqueta"]}/hecho/{k:04d}.tar'; fuera = RAIZ / 'fuera' / f'{l["etiqueta"]}-{k:04d}-{quien}'; fuera.mkdir(parents=True, exist_ok=True); t0 = time.time()
    env = dict(os.environ, GRANJA_FRENO=git('remote', 'get-url', 'origin') + f' refs/heads/parar/{l["etiqueta"]}'); [env.pop(x) for x in ('GRANJA_SUBIR', 'GRANJA_LEER')]
    orden = [str(l['python']), 'granja/obrero.py', l['trabajo'], '--solo', l['pedazos'][k], '--hilos', str(HILOS), '--equipo', 'cpu', '--maquina', f'oracle_{quien}_{k}', '--salida', str(fuera / 'f')]
    try:
        with open(fuera / 'log.txt', 'w+', errors='replace') as log:
            p = subprocess.Popen(orden, cwd=l['carpeta'], env=env, stdout=log, stderr=subprocess.STDOUT); vuelta = 0
            while p.poll() is None:
                time.sleep(1); vuelta += 1
                if vuelta % 12 == 0 and nombres(donde): p.kill(); p.wait(); return decir(l['etiqueta'], k, 'otra lo termino antes')
            log.seek(0); texto = log.read()
        if p.returncode: pedir(SUBIR + f'{l["etiqueta"]}/error/{k:04d}.txt', texto[-6000:].encode()); return decir(l['etiqueta'], k, 'FALLO', texto[-300:])
        if 'Frenado' in texto: return decir(l['etiqueta'], 'frenado')
        r = pedir(SUBIR + donde, empacar(fuera / 'f')); decir(l['etiqueta'], k, f'listo en {time.time() - t0:.0f} s', f'pero no se pudo subir ({r})' if isinstance(r, int) else '')
    finally: shutil.rmtree(fuera, ignore_errors=True)


def main():
    cola, turno, puestos = Cola(), threading.Lock(), int(os.environ.get('GRANJA_PUESTOS', 0)) or max(1, round(os.cpu_count() / HILOS)); una_vez = '--una-vez' in sys.argv
    from obrero import procesador
    decir(f'{YO}: {os.cpu_count()} hilos, {puestos} pedazos a la vez')

    def vida():
        while True: pedir(SUBIR + 'vivas/' + YO, json.dumps(dict(maquina=YO, procesador=procesador(), hilos=os.cpu_count(), pedazos_a_la_vez=puestos, t=time.time())).encode()); time.sleep(120)
    threading.Thread(target=vida, daemon=True).start()

    def puesto(i):
        quien = f'{YO}-{i}'
        while True:
            try:
                with turno:
                    cola.refrescar()
                    if cola.cambio: return
                    mio = cola.siguiente(quien)
                if mio: hacer(*mio, quien); continue
                if una_vez: return
            except Exception as e: decir('problema:', type(e).__name__, str(e)[:300])
            time.sleep(12)
    hilos = [threading.Thread(target=puesto, args=(i,)) for i in range(puestos)]; [h.start() for h in hilos]; [h.join() for h in hilos]


if __name__ == '__main__': main()
