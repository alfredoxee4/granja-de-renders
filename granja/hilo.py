#!/usr/bin/env python3
"""Lo que hace la computadora de cada hilo de Claude (lo llama obrar.sh): su parte de la animacion y, al terminar, lo que a los demas les falte.
Entrega cada cuadro apenas sale, asi que un hilo lento, o que se corta, no deja nada a medias.   python hilo.py NUMERO CARPETA_COMPARTIDA CARPETA_LOCAL"""
import json, os, random, shutil, subprocess, sys, threading, time
from pathlib import Path

N, AQUI, L = int(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); sys.path.insert(0, str(L)); fin = time.time() + 8.3 * 60     # cada orden puede durar 10 minutos
from obrero import comprimir, repartir, tareas

T = json.loads((L / 'trabajo.json').read_text()); H = json.loads((AQUI / 'hilos.json').read_text()); DE = H['hilos']; numeros = H.get('numeros') or list(range(DE)); PUESTO = numeros.index(N) if N in numeros else None; pedidos = tareas(T); lugar = {t: i // DE for i, t in enumerate(pedidos)}
ext = 'exr' if T.get('formato') == 'EXR' else 'png'; piezas, fuera, log = AQUI / 'piezas', L / f'fuera_{N}', L / f'log_{N}.txt'; archivo = lambda t: Path(t[0]) / f'c_{t[1]:04d}.{ext}'; candado = threading.Lock(); ya = set(); proceso = None; frenado = (AQUI / 'parar.txt').exists


def hechos():
    hay = {(e, x.name) for e in {e for e, _ in pedidos} if (piezas / e).is_dir() for x in (piezas / e).iterdir()}
    return {t for t in pedidos if (t[0], archivo(t).name) in hay}


def entregar():
    with candado:
        for t in pedidos:
            de, a = fuera / archivo(t), piezas / archivo(t)
            if t in ya or not de.exists(): continue
            if not a.exists(): a.parent.mkdir(parents=True, exist_ok=True); tmp = a.parent / f'_{N}_{a.name}'; shutil.copyfile(de, tmp); os.replace(tmp, a)
            ya.add(t)
        if (fuera / '_registro').is_dir():
            (piezas / '_registro').mkdir(parents=True, exist_ok=True)
            for r in (fuera / '_registro').glob('*.jsonl'): shutil.copyfile(r, piezas / '_registro' / r.name)


def renderizar(lista):
    global proceso; orden = ';'.join(f'{e}:{comprimir(f for s, f in lista if s == e)}' for e in dict.fromkeys(e for e, _ in lista))
    with open(log, 'a') as f: proceso = subprocess.Popen([sys.executable, L / 'obrero.py', L / 'trabajo.json', '--solo', orden, '--equipo', 'cpu', '--maquina', f'hilo_{N}', '--minutos', f'{(fin - time.time()) / 60:.2f}', '--salida', fuera, '--vistos', piezas], stdout=f, stderr=subprocess.STDOUT)
    return proceso.wait()


def cada_rato():
    while True:
        time.sleep(15)
        try: entregar()
        except OSError as e: print('No se pudo entregar, lo intento otra vez:', e)
        if proceso and frenado(): proceso.kill()


def tarda():
    """Segundos que le toma un cuadro a esta computadora (0 si aun no ha hecho ninguno)."""
    s = sorted(json.loads(l)['segundos'] for r in (fuera / '_registro').glob('*.jsonl') for l in r.read_text().splitlines())
    return s[len(s) // 2] if s else 0


def elegir(faltan):
    """Escena por escena, para poder entregar cada una apenas este: primero lo suyo de esa escena y despues los ultimos de la cola de los demas, sin
    repetir lo que alguien ya tiene en las manos: el primero que le falta a cada uno, y lo que otro ayudante anoto en ayuda/. Solo cuando todo esta en
    manos de alguien lo repite, por si ese se corto."""
    falta = set(faltan); ocupado = {next((t for t in repartir(pedidos, k, DE) if t in falta), None) for k in range(DE) if k != PUESTO}; mia = set(repartir(pedidos, PUESTO, DE)) if PUESTO is not None else set()
    for x in (AQUI / 'ayuda').glob('*.json'):
        try: d = json.loads(x.read_text())
        except (OSError, ValueError): continue
        if x.stem != str(N) and time.time() - d['hora'] < 600: ocupado.add(tuple(d['cuadro']))
    for e in dict.fromkeys(e for e, _ in faltan):
        de = [t for t in faltan if t[0] == e]; mios = [t for t in de if t in mia and t not in ocupado]; libres = [t for t in de if t not in ocupado]
        if mios: return mios
        if libres: break
    cola = sorted(libres or faltan, key=lambda t: -lugar[t]); mios = random.sample(cola[:max(1, len(cola) // 2)], 1)
    (AQUI / 'ayuda').mkdir(exist_ok=True); (AQUI / 'ayuda' / f'{N}.json').write_text(json.dumps(dict(cuadro=mios[0], hora=time.time()))); return mios


threading.Thread(target=cada_rato, daemon=True).start(); entregar(); fallos = 0
while not frenado() and time.time() + max(5, 1.3 * tarda()) < fin and fallos < 2:      # no empieza un cuadro que no alcanza a terminar en esta vuelta
    faltan = [t for t in pedidos if t not in hechos()]
    if not faltan: break
    mios = elegir(faltan)
    antes = time.time(); fallos = fallos + 1 if renderizar(mios) else 0; entregar()
    if time.time() - antes < 5: time.sleep(5)
faltan = [t for t in pedidos if t not in hechos()]; texto = f'{AQUI.name}: van {len(pedidos) - len(faltan)} de {len(pedidos)} cuadros entre todos; el hilo {N} entrego {len(ya)}.'
if not faltan: print(texto, 'TERMINE')
elif frenado(): print(texto, 'Los demas ya no hacen falta. TERMINE')
elif fallos: print('\n'.join(log.read_text(errors='replace').splitlines()[-12:])[-1500:]); print(texto, 'Hubo un error. REPITE una vez; si vuelve a salir, para aqui y cuentalo.')
else: print(texto, 'REPITE')
