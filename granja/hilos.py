#!/usr/bin/env python3
"""Reparte parte de un trabajo entre hilos de Claude: cada hilo tiene su propia computadora de 4 nucleos,
unas 1,3 veces la media de GitHub.
Los hilos hacen escenas completas y GitHub (con Oracle) las demas, asi cada equipo entrega sus videos y no hay que volver a mezclar cuadros.

    python granja/hilos.py avisar                                                 viene otra animacion: los hilos que se abran van instalando Blender y la esperan
    python granja/hilos.py preparar gokart gokart-v1 --hilos 20 [--oracle 6]      copia lo necesario a la carpeta compartida y dice que lanzar
    python granja/hilos.py ver gokart-v1                                          que ha llegado
    python granja/hilos.py parar gokart-v1                                        ya no hacen falta: en medio minuto se van todos
    python granja/hilos.py juntar gokart-v1 SALIDA                                une y revisa lo de los hilos
"""
import argparse, itertools, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI))
from obrero import comprimir, rango, repartir, solo, tareas

COMPARTIDA = Path(os.environ.get('GRANJA_COMPARTIDA', '/mnt/project-files/granja/hilos'))
OBRAR = '''#!/usr/bin/env bash
# Un obrero en la computadora de un hilo de Claude.   bash obrar.sh NUMERO     (se repite igual mientras diga REPITE)
# Siempre trabaja en la animacion que diga actual.txt: si cambia, en la siguiente vuelta sigue con la nueva
set -uo pipefail
N=$1; RAIZ=$(cd "$(dirname "$0")" && pwd); E=$(cat "$RAIZ/actual.txt"); AQUI="$RAIZ/$E"; L=/tmp/granja_$E; mkdir -p "$L"
PAQ=$(python3 -c "import json; print(json.load(open('$AQUI/hilos.json'))['paquetes'])"); V=/tmp/granja_v_$(echo "$PAQ" | md5sum | cut -c1-8)
[ -f "$V/listo" ] || { { command -v uv > /dev/null || python3 -m pip install -q --break-system-packages uv; } && uv venv -q --allow-existing --python 3.13 "$V" && uv pip install -q --python "$V" $PAQ && touch "$V/listo"; } || { echo "No se pudo preparar Python. REPITE una vez; si vuelve a salir, para aqui y cuentalo."; exit 1; }
# viene.txt avisa que se prepara otra animacion: espera aqui, con todo ya instalado, en vez de irse
for i in $(seq 95); do [ "$(cat "$RAIZ/viene.txt" 2>/dev/null)" = "$E" ] && [ "$(cat "$RAIZ/actual.txt")" = "$E" ] || break; sleep 5; done
# La carpeta compartida tarda en refrescarse: quien haya esperado nunca da por terminada la anterior, vuelve a mirar
[ "$i" -gt 1 ] && sleep 10; [ "$i" -gt 1 ] || [ "$(cat "$RAIZ/actual.txt")" != "$E" ] && { echo "Viene la siguiente animacion. REPITE"; exit 0; }
[ -f "$L/listo" ] || { find "$AQUI" -maxdepth 1 -type f -exec cp {} "$L/" \\; && touch "$L/listo"; } || { echo "No se pudo copiar el trabajo. REPITE una vez; si vuelve a salir, para aqui y cuentalo."; exit 1; }
exec "$V/bin/python" "$L/hilo.py" "$N" "$AQUI" "$L"
'''


def preparar(a):
    T = json.loads((AQUI / 'trabajos' / a.nombre / 'trabajo.json').read_text()); largo = {e['escena']: len(rango(e['cuadros'])) for e in T['escenas']}; total = sum(largo.values())
    # Cuadros que hace cada equipo hasta que terminan a la vez: la media de GitHub vale 1, un hilo 1,3 y arranca 2 minutos despues
    github, nube = a.maquinas * .88 + a.oracle, a.hilos * 1.3; meta = total * nube / (github + nube) - 2 * 60 / a.segundos * nube * github / (github + nube)
    if a.escenas: mios = solo(a.escenas)
    else:
        grupos = (g for n in range(1, len(largo)) for g in itertools.combinations(largo, n)); mias = min(grupos, key=lambda g: abs(sum(largo[e] for e in g) - meta), default=())
        if not mias: sys.exit('Con una sola escena no se puede repartir por escenas: lanzala solo en GitHub y Oracle, o di con --escenas que cuadros hacen los hilos')
        mios = [t for t in tareas(T) if t[0] in mias]
    por_escena = lambda lista: {e: comprimir(f for s, f in lista if s == e) for e in largo if any(s == e for s, _ in lista)}
    d = COMPARTIDA / a.etiqueta; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); mio = dict(T, escenas=[dict(escena=e, cuadros=c) for e, c in por_escena(mios).items()]); resto = por_escena([t for t in tareas(T) if t not in set(mios)])
    for f in (AQUI / 'trabajos' / a.nombre).iterdir():
        if f.is_file() and f.name != 'trabajo.json': shutil.copy(f, d / f.name)
    shutil.copy(AQUI / 'obrero.py', d); shutil.copy(AQUI / 'hilo.py', d); (d / 'trabajo.json').write_text(json.dumps(mio, ensure_ascii=False)); numeros = rango(a.numeros) if a.numeros else list(range(min(a.hilos, len(tareas(mio))))); n = len(numeros)
    if a.sigue: shutil.copytree(COMPARTIDA / a.sigue / 'piezas', d / 'piezas', ignore=lambda c, x: [y for y in x if y.startswith('_') and y != '_registro'], dirs_exist_ok=True)
    paquetes = ' '.join(([f'bpy=={T["blender"]}'] if T.get('tipo') != 'comando' else []) + T.get('paquetes', []) + ['numpy', 'OpenEXR'])
    (d / 'hilos.json').write_text(json.dumps(dict(hilos=n, numeros=numeros, paquetes=paquetes))); (COMPARTIDA / 'obrar.sh').write_text(OBRAR); (COMPARTIDA / 'actual.txt').write_text(a.etiqueta)
    print(f'Hilos ({n}): {", ".join(por_escena(mios))}: {len(mios)} cuadros, {len(mios) / n:.1f} cada uno (meta {meta:.0f})')
    print('GitHub y Oracle:\n  ' + f'ORACLE={a.oracle:g} granja/lanzar.sh {a.nombre} {a.etiqueta} "' + ';'.join(f'{e}:{c}' for e, c in resto.items()) + f'" {a.maquinas}')
    print(f'Cada hilo, con su numero ({comprimir(numeros)}):\n  bash {COMPARTIDA}/obrar.sh NUMERO', flush=True)
    if (COMPARTIDA / 'viene.txt').exists(): time.sleep(20); (COMPARTIDA / 'viene.txt').unlink()      # despues de que todos vean la nueva


def avisar(a): (COMPARTIDA / 'obrar.sh').write_text(OBRAR); (COMPARTIDA / 'viene.txt').write_text((COMPARTIDA / 'actual.txt').read_text()); print('Los hilos que se abran ahora esperan a la siguiente animacion (borrar viene.txt para que se vayan)')


def parar(a): (COMPARTIDA / a.etiqueta / 'parar.txt').write_text('frenado'); print(f'Frenados los hilos de {a.etiqueta}')


def ver(a):
    d = COMPARTIDA / a.etiqueta; T = json.loads((d / 'trabajo.json').read_text()); H = json.loads((d / 'hilos.json').read_text()); n = H['hilos']; numeros = H.get('numeros') or list(range(n)); pedidos = tareas(T); p = d / 'piezas'
    hay = {(e, x.name) for e in dict.fromkeys(e for e, _ in pedidos) if (p / e).is_dir() for x in (p / e).iterdir() }; ext = 'exr' if T.get('formato') == 'EXR' else 'png'; tiene = lambda t: (t[0], f'c_{t[1]:04d}.{ext}') in hay
    por = {numeros[k]: f'{sum(map(tiene, mios))}/{len(mios)}' for k in range(n) for mios in [repartir(pedidos, k, n)]}; faltan = [t for t in pedidos if not tiene(t)]
    print(f'{len(pedidos) - len(faltan)} de {len(pedidos)} cuadros. Por hilo: {por}')
    if faltan: print('Faltan: ' + ';'.join(f'{e}:{comprimir(f for s, f in faltan if s == e)}' for e in dict.fromkeys(e for e, _ in faltan)))
    return d


def juntar(a):
    d = ver(a); t = Path('/tmp') / f'hilos_{a.etiqueta}'; T = json.loads((d / 'trabajo.json').read_text()); quiero = a.escenas.split(',') if a.escenas else [e['escena'] for e in T['escenas']]; lista = [x for x in tareas(T) if x[0] in quiero]
    def traer(f):
        x = t / f.relative_to(d / 'piezas')
        if not x.exists() or f.parent.name == '_registro': x.parent.mkdir(parents=True, exist_ok=True); shutil.copy(f, x)
    with ThreadPoolExecutor(16) as h: list(h.map(traer, [x for c in [*quiero, '_registro'] if (d / 'piezas' / c).is_dir() for x in (d / 'piezas' / c).iterdir() if not x.name.startswith('_')]))      # la carpeta compartida va por red: de a uno seria lento
    subprocess.run([sys.executable, AQUI / 'juntar.py', 'unir', d / 'trabajo.json', '--solo', ';'.join(f'{e}:{comprimir(f for s, f in lista if s == e)}' for e in quiero), '--cuadros', t, '--salida', a.salida, '--entrega', a.entrega], check=True)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='orden', required=True)
s.add_parser('avisar'); p = s.add_parser('preparar'); p.add_argument('nombre'); p.add_argument('etiqueta'); p.add_argument('--hilos', type=int, default=20); p.add_argument('--maquinas', type=int, default=40); p.add_argument('--oracle', type=float, default=0); p.add_argument('--segundos', type=float, default=91, help='segundos por cuadro en la media de GitHub'); p.add_argument('--escenas', default='', help='que hacen los hilos, por ejemplo "01_chasis:1-90;04_ruedas:7" (vacio = lo decide la cuenta)'); p.add_argument('--numeros', default='', help='los hilos que de verdad estan trabajando, por ejemplo 0-11,17,20'); p.add_argument('--sigue', default='', help='etiqueta anterior de los hilos: aprovecha los cuadros que ya hicieron')
p = s.add_parser('ver'); p.add_argument('etiqueta'); p = s.add_parser('parar'); p.add_argument('etiqueta'); p = s.add_parser('juntar'); p.add_argument('etiqueta'); p.add_argument('salida'); p.add_argument('--escenas', default='', help='solo estas, separadas por comas: para entregar cada una apenas este completa'); p.add_argument('--entrega', default='ffv1')
a = ap.parse_args(); globals()[a.orden](a)
