#!/usr/bin/env python3
"""Corre en GitHub, a la vez que las demas maquinas: espera los pedazos que hacen las de Oracle y los deja en una carpeta.
    python recoger.py ETIQUETA "[120, 121, 122]" --salida fuera
Nunca hace fallar el trabajo: lo que Oracle no haga sale en «faltan», y GitHub lo reparte entre sus maquinas (el refuerzo de granja.yml).
Deja de esperar si ninguna maquina de Oracle da señales de vida, o si pasan 12 minutos sin que llegue un pedazo nuevo."""
import argparse, io, json, os, sys, tarfile, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI), str(AQUI.parent)]
ap = argparse.ArgumentParser(); ap.add_argument('etiqueta'); ap.add_argument('pedazos'); ap.add_argument('--salida', default='fuera'); ap.add_argument('--espera', type=float, default=12, help='minutos sin nada nuevo'); ap.add_argument('--arranque', type=float, default=4, help='minutos para que alguna se reporte'); a = ap.parse_args()
faltan = set(json.loads(a.pedazos)); total = len(faltan); salida = Path(a.salida); salida.mkdir(exist_ok=True); empece = ultimo = time.time(); enlace = AQUI / 'deposito.txt'


def vivas():
    """Cuantas maquinas de Oracle se han reportado en los ultimos 10 minutos (lo hacen cada 2)."""
    n = 0
    for v in nombres('vivas/'):
        try: n += time.time() - json.loads(pedir(LEER + v))['t'] < 600
        except (TypeError, ValueError, KeyError): pass
    return n


if enlace.exists():
    os.environ.setdefault('GRANJA_LEER', enlace.read_text().strip()); os.environ.setdefault('GRANJA_SUBIR', '-')
    from ayudante import LEER, decir, nombres, pedir
    from obrero import vigilar_freno
    vigilar_freno()
    while faltan:
        try:
            listos = {int(n.rsplit('/', 1)[1][:4]): n for n in nombres(a.etiqueta + '/hecho/')}; nuevos = 0
            for k in sorted(faltan & set(listos)):
                b = pedir(LEER + listos[k])
                if isinstance(b, int): continue
                try:
                    with tarfile.open(fileobj=io.BytesIO(b)) as t: t.extractall(salida, filter='data')
                except tarfile.TarError as e: decir('Pedazo', k, 'dañado:', e); continue
                faltan.discard(k); ultimo = time.time(); nuevos += 1
            if nuevos: decir(f'De Oracle han llegado {total - len(faltan)} de {total} pedazos')
            if faltan and time.time() - empece > a.arranque * 60 and not vivas(): decir('Ninguna maquina de Oracle da señales de vida'); break
        except OSError as e: decir('El deposito no contesta:', e)
        if faltan and time.time() - ultimo > a.espera * 60: decir(f'{a.espera:g} minutos sin nada nuevo. Errores que dejaron: {nombres(a.etiqueta + "/error/")}'); break
        if faltan: time.sleep(10)
print(f'Oracle hizo {total - len(faltan)} de {total} pedazos. Para GitHub quedan {len(faltan)}: {sorted(faltan)}')
if 'GITHUB_OUTPUT' in os.environ:
    with open(os.environ['GITHUB_OUTPUT'], 'a') as f: f.write(f'faltan={json.dumps(sorted(faltan))}\n')
