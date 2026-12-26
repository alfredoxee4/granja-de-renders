#!/usr/bin/env python3
"""Corre en un puesto de Oracle (una funcion, o un pedacito de una maquina de Batch o Data Flow): aparta pedazos de la cola, los hace y los sube.

    GRANJA_SUBIR=... GRANJA_LEER=... python3 funcion.py                  de guardia: ayuda en cada lanzamiento que haya, uno tras otro
    GRANJA_SUBIR=... GRANJA_LEER=... python3 funcion.py ETIQUETA SHA     solo ese lanzamiento

De guardia se va solo cuando pasa 10 minutos sin nada que hacer (GRANJA_OCIO), y siempre antes de GRANJA_MINUTOS (57: una funcion dura una hora como
mucho). Los lanzamientos que puede ayudar son las ramas oracle/ETIQUETA, que pone lanzar.sh.

Una funcion ya trae Blender y numpy, no tiene git, solo escribe en /tmp, y lo que escribe ahi cuenta como memoria (3 GB para todo). Por eso baja nada
mas los archivos que hacen falta, tal como estaban en ese lanzamiento, y solo hace trabajos de Blender. Donde hay git y uv (y entonces, disco), los
puestos de una misma maquina comparten lo que bajan, cada uno usa sus propios nucleos, y tambien hacen animaciones de codigo.
Lo que no cabe en un puesto chico (menos de 4 hilos) se anota en ETIQUETA/chico/ y lo hacen los grandes; lo que falla por otra cosa, en ETIQUETA/error/
y lo hace GitHub. Como se encienden: LEEME.md.
"""
import collections, contextlib, fcntl, hashlib, json, os, random, re, resource, shutil, subprocess, sys, tempfile, threading, time, urllib.request, uuid
from pathlib import Path

EMPECE = time.time(); ETIQUETA, SHA = (sys.argv[1:] + ['', ''])[:2]; REPO = 'alfredoxee4/granja-de-renders'; YO = f'{os.environ.get("GRANJA_NOMBRE", "funcion")}-{uuid.uuid4().hex[:8]}'
CODIGO = all(map(shutil.which, ('git', 'uv'))); COMUN = Path(os.environ.get('GRANJA_COMUN', '/tmp/granja-comun')) if CODIGO else None      # la carpeta que comparten los puestos de una maquina
PROPIA = CODIGO and 'GRANJA_RAIZ' not in os.environ and tempfile.TemporaryDirectory(prefix='granja-', ignore_cleanup_errors=True)      # si nadie le dio una carpeta, usa una suya y al salir la borra
AQUI = Path(os.environ.setdefault('GRANJA_RAIZ', PROPIA.name if PROPIA else '/tmp/granja')); HILOS = os.environ.get('GRANJA_HILOS', '2'); CHICO = int(HILOS) < 4
FIN = EMPECE + 60 * float(os.environ.get('GRANJA_MINUTOS', 57)); NADA, AJENO = 10, 11      # salidas: no habia nada libre; no es un trabajo para este puesto


def abrir(url):
    for i in range(6):
        try: return urllib.request.urlopen(url, timeout=60)
        except OSError as e:
            if getattr(e, 'code', 500) in (400, 404) or i == 5: raise
            time.sleep(2 ** i)


@contextlib.contextmanager
def turno(cosa):
    """Los puestos de una misma maquina pasan de a uno: el primero la baja o la instala, y los demas la encuentran hecha."""
    if not COMUN: yield; return
    COMUN.mkdir(parents=True, exist_ok=True)
    with open(COMUN / f'{cosa}.turno', 'w') as f: fcntl.flock(f, fcntl.LOCK_EX); yield


def bajar(ruta, sha=SHA, donde=AQUI):
    """Un archivo del proyecto, tal como estaba al lanzar."""
    f = donde / ruta; g = COMUN / sha / ruta if COMUN else f; parte = g.with_name(g.name + '.parte'); [x.parent.mkdir(parents=True, exist_ok=True) for x in (f, g)]
    with turno(sha):
        for _ in range(5):
            if COMUN and g.exists(): break
            with abrir(f'{os.environ.get("GRANJA_ORIGEN") or f"https://raw.githubusercontent.com/{REPO}"}/{sha}/{ruta}') as r, open(parte, 'wb') as s: shutil.copyfileobj(r, s)
            if not getattr(r, 'length', 0): parte.replace(g); break      # si la red se corta a mitad, faltan bytes y se baja otra vez
        else: raise OSError(f'{ruta} llega cortado')
    if COMUN: f.unlink(missing_ok=True); f.symlink_to(g) if g.stat().st_size > 2 ** 20 else shutil.copyfile(g, f)
    return f


def ramas():
    """Las ramas del proyecto y a que cambio apuntan. La lista se puede leer sin tener git, y los puestos de una maquina la piden una sola vez."""
    def pedirla():
        with abrir(os.environ.get('GRANJA_RAMAS') or f'https://github.com/{REPO}/info/refs?service=git-upload-pack') as r: return r.read()
    with turno('ramas'):
        g = COMUN and COMUN / 'ramas'
        if not g: lista = pedirla()
        elif g.exists() and time.time() - g.stat().st_mtime < 15: lista = g.read_bytes()
        else: lista = pedirla(); g.write_bytes(lista)
    return {b: a for a, b in re.findall(r'(\w{1,40}) refs/heads/([\w./-]+)', lista.decode('utf8', 'replace'))}


def cerrado():
    """Si ya se entrego o lo frenaron."""
    try: return bool({f'parar/{ETIQUETA}', f'resultados/{ETIQUETA}'} & set(ramas()))
    except OSError: return False


def ya_esta(donde):
    try: return bool(nombres(donde))
    except OSError: return False


def sus_nucleos():
    """En una maquina con varios puestos, cada uno se queda con sus propios nucleos y asi no se estorban. Lo que devuelve los aparta hasta que salga."""
    todos = sorted(os.sched_getaffinity(0)); h = int(HILOS)
    if not COMUN or len(todos) < 2 * h: return
    COMUN.mkdir(parents=True, exist_ok=True)
    for i in range(len(todos) // h):
        f = open(COMUN / f'puesto-{i}', 'w')
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: f.close(); continue
        os.sched_setaffinity(0, todos[i * h:(i + 1) * h]); return f


def preparar_codigo(T, trabajo):
    """Para una animacion de codigo: trae su carpeta entera y arma un Python con lo que pide, igual al que arma preparar.sh en GitHub. Devuelve ese Python."""
    carpeta = str(Path(trabajo).parent); d = COMUN / f'{SHA}-{Path(carpeta).name}'; paquetes = sorted({*T.get('paquetes', []), 'numpy', 'opencv-python-headless', 'imageio-ffmpeg', 'OpenEXR'})
    v = COMUN / ('v-' + hashlib.sha256(' '.join(paquetes).encode()).hexdigest()[:10])
    correr = lambda *orden: subprocess.run([str(x) for x in orden], check=True, stdout=subprocess.DEVNULL, timeout=900, env={**os.environ, 'UV_CACHE_DIR': str(COMUN / 'uv')})
    with turno(SHA):
        if not (d / '.git/listo').exists():
            shutil.rmtree(d, ignore_errors=True); correr('git', 'init', '-q', d); git = lambda *orden: correr('git', '-C', d, *orden)
            git('remote', 'add', 'origin', os.environ.get('GRANJA_GIT') or f'https://github.com/{REPO}'); git('sparse-checkout', 'set', '--no-cone', f'/{carpeta}/')
            git('fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', SHA); git('checkout', '-q', 'FETCH_HEAD'); (d / '.git/listo').touch()
    with turno(v.name):
        if not (v / 'listo').exists(): correr('uv', 'venv', '-q', '--allow-existing', '--python', sys.executable, v); correr('uv', 'pip', 'install', '-q', '--python', v, *paquetes); (v / 'listo').touch()
    shutil.copytree(d / carpeta, AQUI / carpeta, dirs_exist_ok=True); os.environ.update(PYTHON_CPU_COUNT=HILOS, OMP_NUM_THREADS=HILOS); return str(v / 'bin/python')


def hacer(k, pieza, trabajo, python):
    """Hace un pedazo y lo sube. Devuelve «listo», «fallo», «no cupo» o «nada» (otro lo termino antes, lo frenaron o se acabo la hora)."""
    fuera = AQUI / 'fuera'; shutil.rmtree(fuera, ignore_errors=True); fuera.mkdir(); donde = f'{ETIQUETA}/hecho/{k:04d}.tar'; t0 = time.time(); vuelta = 0
    env = {c: v for c, v in os.environ.items() if c not in ('GRANJA_SUBIR', 'GRANJA_LEER')}      # los enlaces no salen de este programa
    with open(fuera / 'log.txt', 'w+', errors='replace') as log:
        # En su propio grupo: una animacion de codigo puede abrir otros programas, y al soltarla se tienen que ir todos
        p = subprocess.Popen([python, 'granja/obrero.py', trabajo, '--solo', pieza, '--hilos', HILOS, '--equipo', 'cpu', '--maquina', f'oracle_{YO}_{k}', '--salida', str(fuera / 'f')], cwd=AQUI, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        while p.poll() is None:
            time.sleep(1); vuelta += 1
            if time.time() > FIN + 90 or vuelta % 20 == 0 and ya_esta(donde) or vuelta % 60 == 0 and cerrado(): os.killpg(p.pid, 9); p.wait(); decir(pieza, 'soltado'); return 'nada'
        log.seek(0); texto = log.read()
    pico = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2 ** 20
    if p.returncode:
        chico = CHICO and p.returncode == -9; motivo = 'no cupo en la memoria' if p.returncode == -9 else f'salida {p.returncode}'; decir(pieza, f'FALLO ({motivo}, pico {pico:.2f} GB)', texto[-300:])
        pedir(SUBIR + f'{ETIQUETA}/{"chico" if chico else "error"}/{k:04d}.txt', f'{YO}: {pieza}: {motivo}, pico {pico:.2f} GB\n{texto[-5000:]}'.encode()); return 'no cupo' if chico else 'fallo'
    r = pedir(SUBIR + donde, empacar(fuera / 'f')); decir(pieza, f'listo en {time.time() - t0:.0f} s, pico {pico:.2f} GB', f'pero no se pudo subir ({r})' if isinstance(r, int) else ''); return 'fallo' if isinstance(r, int) else 'listo'


def main():
    L = json.loads(bajar('granja/LANZAR.json').read_text()); etiqueta = re.sub(r'[^\w-]', '', L['etiqueta'])
    if etiqueta != ETIQUETA: print(f'En {SHA[:8]} el lanzamiento es «{etiqueta}», no «{ETIQUETA}»'); return AJENO
    if time.time() - L.get('hora', EMPECE) > 6 * 3600: print(f'{ETIQUETA} es de hace mas de 6 horas'); return AJENO
    for x in ('granja/obrero.py', 'granja/plan.py', 'granja/oracle/ayudante.py'): bajar(x)
    trabajo = L['trabajo']; T = json.loads(bajar(trabajo).read_text()); codigo = T.get('tipo') == 'comando'
    if codigo and not CODIGO: print(f'{ETIQUETA} es una animacion de codigo, y este puesto solo hace trabajos de Blender'); return AJENO
    # Aqui no se pueden instalar librerias de Ubuntu: GRANJA_LIBRERIAS dice, con esos mismos nombres, cuales ya estan
    if faltan := set(T.get('librerias', [])) - set(os.environ.get('GRANJA_LIBRERIAS', '').split()): print(f'{ETIQUETA} pide librerias que aqui no estan:', *sorted(faltan)); return AJENO
    # La misma cuenta que hace GitHub, con el programa de ese lanzamiento: asi nadie repite ni se salta un cuadro
    c = dict(x.split('=', 1) for x in subprocess.run([sys.executable, 'granja/plan.py'], cwd=AQUI, capture_output=True, text=True, check=True).stdout.splitlines()); pedazos = json.loads(c['oracle'])
    sys.path.insert(0, str(AQUI / 'granja/oracle'))
    global SUBIR, decir, empacar, nombres, pedir
    from ayudante import SUBIR, decir, disponibles, empacar, nombres, pedir, tomar
    from obrero import procesador
    escenas = lambda k: {x.split(':')[0] for x in pedazos[k].split(';')}; vistos = set()

    def mios():
        """Los pedazos que este puesto puede tomar. Los que no cupieron en uno chico son lo primero que toman los grandes; y si una escena ya lleva tres,
        los chicos no la intentan mas."""
        libres, _ = disponibles(ETIQUETA, len(pedazos)); no_cupo = {int(n.rsplit('/', 1)[1][:4]) for n in nombres(f'{ETIQUETA}/chico/')}
        if CHICO: veces = collections.Counter(e for k in no_cupo for e in escenas(k)); return [(k, vuelta) for k, vuelta in libres if max(veces[e] for e in escenas(k)) < 3]
        nuevos = no_cupo - vistos; vistos.update(nuevos); return [(k, '-2') for k in nuevos] + libres
    if cerrado() or not mios(): return NADA      # antes de bajar la escena, que es lo que pesa
    vistos.clear(); python = preparar_codigo(T, trabajo) if codigo else sys.executable
    if not codigo: bajar(str(Path(trabajo).with_name(T['archivo'])))
    decir(f'{YO}: listo en {time.time() - EMPECE:.0f} s; {len(pedazos)} pedazos en la cola; {procesador()}')

    def reporte(t): pedir(SUBIR + f'vivas/{ETIQUETA}/{YO}', json.dumps(dict(maquina=YO, procesador=procesador(), hilos=int(HILOS), pedazos_a_la_vez=1, t=t)).encode())
    fin = threading.Event()

    def vida():
        while not fin.is_set(): reporte(time.time()); fin.wait(120)
    latido = threading.Thread(target=vida, daemon=True); latido.start(); tarda, fallos = [], 0
    while fallos < 2:      # si falla dos veces, el problema no es de un cuadro
        if time.time() + 1.4 * max(tarda, default=0) > FIN: decir('Se acaba la hora'); break
        if cerrado(): decir('Este lanzamiento ya termino'); break
        try: libres = mios(); k = next((k for k, vuelta in libres[:25] if tomar(ETIQUETA, f'{k:04d}{vuelta}', YO)), None)
        except OSError as e: decir('El deposito no contesta:', e); fallos += 1; continue
        if k is None:
            if libres: continue
            decir('Ya no queda nada que apartar'); break
        t0 = time.time(); r = hacer(k, pedazos[k], trabajo, python)
        if r == 'listo': tarda.append(time.time() - t0)
        fallos += r == 'fallo'
    fin.set(); latido.join(30); reporte(0)      # asi GitHub no espera por uno que ya se fue
    decir(f'{YO}: {len(tarda)} pedazos' + (f' a {sum(tarda) / len(tarda):.0f} s cada uno' if tarda else '')); return 1 if fallos > 1 else 0 if tarda else NADA


def guardia():
    """Mira cada medio minuto que lanzamientos hay abiertos y ayuda en ellos. Cada uno va en un proceso y una carpeta aparte, con los programas de ese
    lanzamiento, este incluido: GitHub puede entregar el de main con 5 minutos de atraso. No empieza en otro con menos de 7 minutos por delante: es lo que
    le puede tomar un cuadro pesado."""
    ocio = 60 * float(os.environ.get('GRANJA_OCIO', 10)); ultimo = time.time(); luego = {}; print(f'{YO}: de guardia', flush=True)
    while time.time() - ultimo < ocio and FIN - time.time() > 420:
        try: r = ramas()
        except OSError as e: print('GitHub no contesta:', e, flush=True); r = {}
        for rama in sorted(b for b in r if b.startswith('oracle/')):
            e = rama[7:]; antes = time.time()
            if {f'parar/{e}', f'resultados/{e}'} & set(r) or antes < luego.get(rama, 0) or FIN - antes < 420: continue
            uno = AQUI / e
            try: programa = bajar('granja/oracle/funcion.py', r[rama], uno)
            except OSError as x: print(f'{e}: no se pudo bajar el programa:', x, flush=True); continue
            dijo = subprocess.run([sys.executable, str(programa), e, r[rama]], env={**os.environ, 'GRANJA_RAIZ': str(uno), 'GRANJA_MINUTOS': f'{(FIN - antes) / 60:.1f}'}).returncode; shutil.rmtree(uno, ignore_errors=True)
            # Si ya no habia nada libre se asoma otra vez al minuto, por si alguien se cayo; si algo fallo, a los 5; si no es para el, nunca
            luego[rama] = time.time() + {0: 60, NADA: 60, AJENO: 1e6}.get(dijo, 300); ultimo = time.time() if dijo == 0 else ultimo
        time.sleep(random.uniform(20, 40))
    print(f'{YO}: me voy, ' + (f'{ocio / 60:g} minutos sin nada que hacer' if time.time() - ultimo >= ocio else 'se acaba la hora'), flush=True)


if __name__ == '__main__': apartados = sus_nucleos(); sys.exit(main() if ETIQUETA else guardia())
