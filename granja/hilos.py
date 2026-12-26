#!/usr/bin/env python3
"""Reparte parte de un trabajo entre hilos de Claude: cada hilo tiene su propia computadora (4 nucleos), el doble de rapida que la media de GitHub.
Los hilos hacen escenas completas y GitHub (con Oracle) las demas, asi cada equipo entrega sus videos y no hay que volver a mezclar cuadros.

    python granja/hilos.py preparar gokart gokart-v1 --hilos 20 [--oracle 28]     copia lo necesario a la carpeta compartida y dice que lanzar
    python granja/hilos.py ver gokart-v1                                          que ha llegado
    python granja/hilos.py juntar gokart-v1 SALIDA                                une y revisa lo de los hilos
"""
import argparse, itertools, json, os, shutil, subprocess, sys, tarfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI))
from obrero import comprimir, rango, tareas

COMPARTIDA = Path(os.environ.get('GRANJA_COMPARTIDA', '/mnt/project-files/granja/hilos'))
OBRAR = '''#!/usr/bin/env bash
# Un obrero en la computadora de un hilo de Claude.   bash obrar.sh NUMERO     (se repite igual mientras diga REPITE)
set -uo pipefail
N=$1; DE=@DE@; AQUI=$(cd "$(dirname "$0")" && pwd); L=/tmp/granja_@ETIQUETA@; mkdir -p $L
[ -f $L/listo ] || { cp "$AQUI"/obrero.py "$AQUI"/trabajo.json $L/ && find "$AQUI" -maxdepth 1 -type f ! -name '*.sh' ! -name '*.py' ! -name trabajo.json -exec cp {} $L/ \\; && { command -v uv > /dev/null || python3 -m pip install -q --break-system-packages uv; } && uv venv -q --allow-existing --python 3.13 $L/v && uv pip install -q --python $L/v @PAQUETES@ && touch $L/listo; } || { echo "No se pudo preparar. REPITE"; exit 1; }
$L/v/bin/python $L/obrero.py $L/trabajo.json --parte $N --de $DE --equipo cpu --maquina nube_$N --minutos 8 --salida $L/fuera_$N > $L/log.txt 2>&1; R=$?
tail -n 2 $L/log.txt | cut -c1-300
if [ -d $L/fuera_$N ]; then tar -C $L/fuera_$N -cf $L/$N.tar --exclude='_nube*' . && mkdir -p "$AQUI/piezas" && cp $L/$N.tar "$AQUI/piezas/$N.tar.nuevo" && mv "$AQUI/piezas/$N.tar.nuevo" "$AQUI/piezas/$N.tar"; fi
F=$($L/v/bin/python -c "import sys, json; sys.path.insert(0, '$L'); import obrero, pathlib; T = json.load(open('$L/trabajo.json')); e = 'exr' if T.get('formato') == 'EXR' else 'png'; print(sum(not pathlib.Path(f'$L/fuera_$N/{s}/c_{f:04d}.{e}').exists() for s, f in obrero.repartir(obrero.tareas(T), $N, $DE)))")
if [ "$F" = 0 ]; then echo TERMINE; elif [ $R -ne 0 ]; then echo "Hubo un error y faltan $F cuadros. REPITE una vez; si vuelve a salir, para aqui."; else echo "Faltan $F cuadros. REPITE"; fi
'''


def preparar(a):
    T = json.loads((AQUI / 'trabajos' / a.nombre / 'trabajo.json').read_text()); largo = {e['escena']: len(rango(e['cuadros'])) for e in T['escenas']}; total = sum(largo.values())
    # Cuadros que hace cada equipo hasta que terminan a la vez: la media de GitHub vale 1, un hilo 2,1 y arranca 2 minutos despues
    github, nube = a.maquinas * .88 + a.oracle, a.hilos * 2.1; meta = total * nube / (github + nube) - 2 * 60 / a.segundos * nube * github / (github + nube)
    grupos = (g for n in range(1, len(largo)) for g in itertools.combinations(largo, n)); mias = min(grupos, key=lambda g: abs(sum(largo[e] for e in g) - meta), default=())
    if not mias: sys.exit('Con una sola escena no se puede repartir por escenas: lanzala solo en GitHub y Oracle')
    d = COMPARTIDA / a.etiqueta; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); mio = dict(T, escenas=[e for e in T['escenas'] if e['escena'] in mias])
    for f in (AQUI / 'trabajos' / a.nombre).iterdir():
        if f.is_file() and f.name != 'trabajo.json': shutil.copy(f, d / f.name)
    shutil.copy(AQUI / 'obrero.py', d); (d / 'trabajo.json').write_text(json.dumps(mio, ensure_ascii=False)); n = min(a.hilos, len(tareas(mio)))
    paquetes = ' '.join(f"'{p}'" for p in ([f'bpy=={T["blender"]}'] if T.get('tipo') != 'comando' else []) + T.get('paquetes', []) + ['numpy'])
    (d / 'obrar.sh').write_text(OBRAR.replace('@DE@', str(n)).replace('@ETIQUETA@', a.etiqueta).replace('@PAQUETES@', paquetes)); (d / 'hilos.json').write_text(json.dumps(dict(hilos=n)))
    print(f'Hilos ({n}): {", ".join(mias)}: {len(tareas(mio))} cuadros, {len(tareas(mio)) / n:.1f} cada uno (meta {meta:.0f})')
    print('GitHub y Oracle:\n  ' + f'ORACLE={a.oracle:g} granja/lanzar.sh {a.nombre} {a.etiqueta} "' + ';'.join(f'{e["escena"]}:{e["cuadros"]}' for e in T['escenas'] if e['escena'] not in mias) + f'" {a.maquinas}')
    print(f'Cada hilo, con su numero del 0 al {n - 1}:\n  bash {d}/obrar.sh NUMERO')


def ver(a):
    d = COMPARTIDA / a.etiqueta; n = json.loads((d / 'hilos.json').read_text())['hilos']; T = json.loads((d / 'trabajo.json').read_text()); hechos = {}
    for k in range(n):
        try: hechos[k] = sum(m.name.endswith(('.png', '.exr')) for m in tarfile.open(d / 'piezas' / f'{k}.tar'))
        except (OSError, tarfile.TarError): hechos[k] = 0
    print(f'{sum(hechos.values())} de {len(tareas(T))} cuadros. Por hilo: {hechos}'); return d, T, n


def juntar(a):
    d, _, n = ver(a); t = Path('/tmp') / f'hilos_{a.etiqueta}'; shutil.rmtree(t, ignore_errors=True); t.mkdir()
    for k in range(n):
        if (d / 'piezas' / f'{k}.tar').exists():
            with tarfile.open(d / 'piezas' / f'{k}.tar') as x: x.extractall(t, filter='data')
    subprocess.run([sys.executable, AQUI / 'juntar.py', 'unir', d / 'trabajo.json', '--cuadros', t, '--salida', a.salida, '--entrega', a.entrega], check=True)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='orden', required=True)
p = s.add_parser('preparar'); p.add_argument('nombre'); p.add_argument('etiqueta'); p.add_argument('--hilos', type=int, default=20); p.add_argument('--maquinas', type=int, default=40); p.add_argument('--oracle', type=float, default=0); p.add_argument('--segundos', type=float, default=76, help='segundos por cuadro en la media de GitHub')
p = s.add_parser('ver'); p.add_argument('etiqueta'); p = s.add_parser('juntar'); p.add_argument('etiqueta'); p.add_argument('salida'); p.add_argument('--entrega', default='ffv1')
a = ap.parse_args(); globals()[a.orden](a)
