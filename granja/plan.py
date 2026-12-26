#!/usr/bin/env python3
"""Lee granja/LANZAR.json y decide que hace cada maquina. Lo usan GitHub (escribe clave=valor) y las maquinas de Oracle (reparto).

LANZAR.json:  {"trabajo": "granja/trabajos/prueba/trabajo.json", "maquinas": 40, "oracle": 0, "etiqueta": "prueba-1", "solo": "", "entrega": "ffv1"}
  maquinas  cuantas de GitHub (0 = ninguna)
  oracle    a cuantas maquinas de GitHub equivale lo que haya en Oracle (0 = no usarlo). Una maquina de 12 nucleos vale 6; cada funcion, menos de media
  solo      cuadros sueltos para repetir, por ejemplo "01_chasis:12-20,33;04_ruedas:7" (vacio = todo el trabajo)
  entrega   ffv1 (video sin perdida con transparencia), prores (ProRes 4444), cuadros (los archivos tal cual) o nada; se pueden pedir varios con coma
"""
import json, math, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from obrero import duenos, escribir, solo, tareas


def reparto(L, T):
    """Devuelve (peso de cada pedazo, pedazos de GitHub, pedazos de Oracle escritos como cuadros sueltos, cuadros sueltos, total de cuadros)."""
    sueltos = re.sub(r'[^\w.,:; -]', '', L.get('solo', '')); lista = solo(sueltos) if sueltos else tareas(T); total = len(lista)
    oracle = max(0.0, min(float(L.get('oracle', 0)), 200)); n = max(0 if oracle else 1, min(int(L.get('maquinas', 40)), total, 80))
    if oracle: n = min(n, 39)    # el lugar 40 es para la que recibe lo de Oracle
    # GitHub presta maquinas muy distintas (visto en 40: unas hacen un cuadro en 103 s, otras en 160 y otras en 212). Por eso los trabajos grandes
    # van en tres tandas, de pedazos grandes, medianos y chicos: segun se van liberando, las rapidas toman mas pedazos y ayudan a las lentas
    # (termina una cuarta parte antes que con un solo reparto parejo).
    github = [5] * n + [2] * n + [1] * n if total >= 5 * (n + oracle) and L.get('tandas', True) else [8] * n
    # Oracle cuenta como una sola maquina muy rapida. Lo suyo va a una cola, cortado en pedacitos que se emparejan solos: de un cuadro cada uno, o de
    # unos pocos si son muchisimos o si son cuadros de codigo, que salen en un momento
    pesos = github + [8 * oracle] * (oracle > 0); d = duenos(total, pesos); vivos = set(d); suyos = [t for t, k in zip(lista, sorted(d) if T.get('seguidos') else d) if k == len(github)]
    tam = max(1, math.ceil(len(suyos) / (oracle * 3 if T.get('tipo') == 'comando' else 900))) if suyos else 1
    return pesos, [k for k in range(len(github)) if k in vivos], [escribir(suyos[i:i + tam]) for i in range(0, len(suyos), tam)], sueltos, total


def main():
    L = json.loads(Path('granja/LANZAR.json').read_text()); tj = L['trabajo']; T = json.loads(Path(tj).read_text())
    if not re.fullmatch(r'granja/trabajos/[\w.-]+/[\w.-]+\.json', tj): sys.exit(f'El trabajo tiene que estar en granja/trabajos/NOMBRE/: {tj}')
    raras = [e['escena'] for e in T['escenas'] if re.search(r'[^\w. -]', e['escena'])]
    if raras: sys.exit(f'El nombre de una escena solo puede llevar letras, numeros, puntos, guiones y espacios: {raras}')
    pesos, github, oracle, sueltos, total = reparto(L, T)
    limpios = lambda lista, bien: ' '.join(x for x in lista if re.fullmatch(bien, x))
    for k, v in dict(trabajo=tj, carpeta=str(Path(tj).parent), partes=json.dumps(github), oracle=json.dumps(oracle), de=len(pesos), pesos=','.join(map(str, pesos)), solo=sueltos,
                     etiqueta=re.sub(r'[^\w-]', '', L['etiqueta']), entrega=re.sub(r'[^\w,]', '', L.get('entrega', 'ffv1')), aparte='si' if L.get('rama_aparte', True) else 'no',
                     paquetes=limpios(([f'bpy=={T["blender"]}'] if T.get('tipo') != 'comando' else []) + T.get('paquetes', []), r'[\w.\[\],=<>~!+-]+'),
                     librerias=limpios(T.get('librerias', []), r'[\w.+-]+')).items(): print(f'{k}={v}')
    print(f'{total} cuadros: {len(github)} pedazos para GitHub y {len(oracle)} para Oracle ({len(solo(";".join(oracle)))} cuadros)', file=sys.stderr)


if __name__ == '__main__': main()
