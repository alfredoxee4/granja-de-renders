#!/usr/bin/env python3
"""Corre en GitHub, a la vez que las demas maquinas: espera los pedazos que hacen las de Oracle y los deja en una carpeta.
    python recoger.py ETIQUETA '["01_chasis:3", "01_chasis:41"]' --salida fuera
Nunca hace fallar el trabajo: lo que Oracle no haga sale en «faltan», ya repartido en 39 partes o menos, y lo hacen maquinas de GitHub (el
refuerzo de granja.yml). Deja de esperar si nada de Oracle da señales de vida, si a los 10 minutos no ha llegado ninguno, o si pasan 6 sin uno nuevo."""
import argparse, io, json, os, sys, tarfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI), str(AQUI.parent)]
from obrero import escribir, solo, vigilar_freno
ap = argparse.ArgumentParser(); ap.add_argument('etiqueta'); ap.add_argument('pedazos'); ap.add_argument('--salida', default='fuera'); ap.add_argument('--espera', type=float, default=6, help='minutos sin nada nuevo'); ap.add_argument('--primero', type=float, default=10, help='minutos para que llegue el primero'); ap.add_argument('--arranque', type=float, default=6, help='minutos para que alguna se reporte'); a = ap.parse_args()
pedazos = json.loads(a.pedazos); faltan = set(range(len(pedazos))); total = len(faltan); perdidos = set(); salida = Path(a.salida); salida.mkdir(exist_ok=True); empece = ultimo = time.time(); enlace = AQUI / 'deposito.txt'


def vivas():
    """Cuantas maquinas y funciones de Oracle se han reportado en los ultimos 10 minutos (lo hacen cada 2)."""
    def viva(v):
        try: return time.time() - json.loads(pedir(LEER + v))['t'] < 600
        except (TypeError, ValueError, KeyError): return False
    with ThreadPoolExecutor(16) as h: return sum(h.map(viva, nombres('vivas/')))


def traer(k):
    b = pedir(LEER + f'{a.etiqueta}/hecho/{k:04d}.tar')
    if isinstance(b, int): return False
    try:
        with tarfile.open(fileobj=io.BytesIO(b)) as t: t.extractall(salida, filter='data'); return True
    except tarfile.TarError as e: decir('Pedazo', k, 'dañado:', e); return False


if enlace.exists() and pedazos:
    os.environ.setdefault('GRANJA_LEER', enlace.read_text().strip()); os.environ.setdefault('GRANJA_SUBIR', '-')
    from ayudante import LEER, decir, nombres, pedir
    vigilar_freno()
    while faltan - perdidos:
        try:
            hay = nombres(a.etiqueta + '/'); de = lambda c: {int(n.rsplit('/', 1)[1][:4]) for n in hay if f'/{c}/' in n} & faltan; listos = sorted(de('hecho')); perdidos = de('error')
            with ThreadPoolExecutor(8) as h: nuevos = {k for k, bien in zip(listos, h.map(traer, listos)) if bien}
            if nuevos: faltan -= nuevos; ultimo = time.time(); decir(f'De Oracle han llegado {total - len(faltan)} de {total} pedazos' + (f'; {len(perdidos - nuevos)} no pudo hacerlos' if perdidos - nuevos else ''))
            if faltan and ultimo == empece and time.time() - empece > a.arranque * 60 and not vivas(): decir('Nada de Oracle da señales de vida'); break
        except OSError as e: decir('El deposito no contesta:', e)
        plazo = a.espera if ultimo > empece else a.primero
        if faltan and time.time() - ultimo > plazo * 60: decir(f'{plazo:g} minutos sin nada nuevo'); break
        if faltan - perdidos: time.sleep(10)
    if perdidos & faltan: decir('Oracle no pudo con:', ';'.join(pedazos[k] for k in sorted(perdidos & faltan)))
quedan = [t for k in sorted(faltan) for t in solo(pedazos[k])]; n = min(39, len(quedan)); partes = [escribir(quedan[i::n]) for i in range(n)]
print(f'Oracle hizo {total - len(faltan)} de {total} pedazos. Para GitHub quedan {len(quedan)} cuadros: {escribir(quedan)}')
if 'GITHUB_OUTPUT' in os.environ:
    with open(os.environ['GITHUB_OUTPUT'], 'a') as f: f.write(f'faltan={json.dumps(partes)}\n')
