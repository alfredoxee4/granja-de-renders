#!/usr/bin/env python3
"""Corre en GitHub, antes de juntar: espera los pedazos que hacen las maquinas de Oracle y los pone con los demas.
    python recoger.py ETIQUETA "[120, 121, 122]" --salida fuera
Si pasan 12 minutos sin que llegue ninguno nuevo, deja de esperar: los cuadros que falten los termina la maquina que junta."""
import argparse, io, json, os, sys, tarfile, time
from pathlib import Path

os.environ.setdefault('GRANJA_LEER', (Path(__file__).parent / 'deposito.txt').read_text().strip()); os.environ.setdefault('GRANJA_SUBIR', '-')
from ayudante import LEER, decir, nombres, pedir

ap = argparse.ArgumentParser(); ap.add_argument('etiqueta'); ap.add_argument('pedazos'); ap.add_argument('--salida', default='fuera'); ap.add_argument('--espera', type=float, default=12); a = ap.parse_args()
faltan = set(json.loads(a.pedazos)); total = len(faltan); ultimo = time.time(); salida = Path(a.salida); salida.mkdir(exist_ok=True)
while faltan:
    listos = {int(n.rsplit('/', 1)[1][:4]): n for n in nombres(a.etiqueta + '/hecho/')}
    for k in sorted(faltan & set(listos)):
        b = pedir(LEER + listos[k])
        if isinstance(b, int): continue
        with tarfile.open(fileobj=io.BytesIO(b)) as t: t.extractall(salida, filter='data')
        faltan.discard(k); ultimo = time.time()
    decir(f'De Oracle han llegado {total - len(faltan)} de {total} pedazos')
    if faltan and time.time() - ultimo > a.espera * 60: decir(f'No espero mas. Faltan: {sorted(faltan)}. Errores: {nombres(a.etiqueta + "/error/")}'); break
    if faltan: time.sleep(10)
