#!/usr/bin/env python3
"""Lo que hace la computadora de cada hilo de Claude (lo llama obrar.sh): su parte de la animacion y, al terminar, lo que a los demas les falte.
Entrega cada cuadro apenas sale, asi que un hilo lento, o que se corta, no deja nada a medias.   python hilo.py NUMERO CARPETA_COMPARTIDA CARPETA_LOCAL"""
import json, os, random, shutil, subprocess, sys, threading, time
from pathlib import Path

N, AQUI, L = int(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); sys.path.insert(0, str(L)); fin = time.time() + 8.3 * 60     # cada orden puede durar 10 minutos
from obrero import comprimir, repartir, tareas

T = json.loads((L / 'trabajo.json').read_text()); DE = json.loads((AQUI / 'hilos.json').read_text())['hilos']; pedidos = tareas(T); lugar = {t: i // DE for i, t in enumerate(pedidos)}
ext = 'exr' if T.get('formato') == 'EXR' else 'png'; piezas, fuera, log = AQUI / 'piezas', L / f'fuera_{N}', L / f'log_{N}.txt'; archivo = lambda t: Path(t[0]) / f'c_{t[1]:04d}.{ext}'; candado = threading.Lock(); ya = set()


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
    orden = ';'.join(f'{e}:{comprimir(f for s, f in lista if s == e)}' for e in dict.fromkeys(e for e, _ in lista))
    with open(log, 'a') as f: return subprocess.run([sys.executable, L / 'obrero.py', L / 'trabajo.json', '--solo', orden, '--equipo', 'cpu', '--maquina', f'hilo_{N}', '--minutos', f'{(fin - time.time()) / 60:.2f}', '--salida', fuera, '--vistos', piezas], stdout=f, stderr=subprocess.STDOUT).returncode


def cada_rato():
    while True:
        time.sleep(15)
        try: entregar()
        except OSError as e: print('No se pudo entregar, lo intento otra vez:', e)


threading.Thread(target=cada_rato, daemon=True).start(); entregar(); fallos = 0
while time.time() < fin and fallos < 2:
    faltan = [t for t in pedidos if t not in hechos()]; mios = [t for t in repartir(pedidos, N, DE) if t in set(faltan)] if N < DE else []
    if not faltan: break
    # Lo suyo primero. Despues ayuda con los ultimos de la cola de los demas, que son los que aun no han empezado
    if not mios: cola = sorted(faltan, key=lambda t: -lugar[t]); mios = random.sample(cola[:max(1, len(cola) // 2)], 1)
    antes = time.time(); fallos = fallos + 1 if renderizar(mios) else 0; entregar()
    if time.time() - antes < 5: time.sleep(5)
faltan = [t for t in pedidos if t not in hechos()]; texto = f'{AQUI.name}: van {len(pedidos) - len(faltan)} de {len(pedidos)} cuadros entre todos; el hilo {N} entrego {len(ya)}.'
if not faltan: print(texto, 'TERMINE')
elif fallos: print('\n'.join(log.read_text(errors='replace').splitlines()[-12:])[-1500:]); print(texto, 'Hubo un error. REPITE una vez; si vuelve a salir, para aqui y cuentalo.')
else: print(texto, 'REPITE')
