#!/usr/bin/env python3
"""Lee granja/LANZAR.json y decide que hace cada maquina. Lo usan GitHub (escribe clave=valor) y las maquinas de Oracle (reparto).

LANZAR.json:  {"trabajo": "granja/trabajos/prueba/trabajo.json", "maquinas": 40, "oracle": 0, "etiqueta": "prueba-1", "solo": "", "entrega": "ffv1"}
  maquinas  cuantas de GitHub (0 = ninguna)
  oracle    a cuantas maquinas de GitHub equivalen las de Oracle que esten encendidas (0 = no usarlas); cada una de 6 nucleos vale unas 3
  solo      cuadros sueltos para repetir, por ejemplo "01_chasis:12-20,33;04_ruedas:7" (vacio = todo el trabajo)
  entrega   ffv1 (video sin perdida con transparencia), prores (ProRes 4444), cuadros (los archivos tal cual) o nada; se pueden pedir varios con coma
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from obrero import duenos, solo, tareas


def reparto(L, T):
    """Devuelve (peso de cada pedazo, pedazos de GitHub, pedazos de Oracle, cuadros sueltos, total de cuadros)."""
    sueltos = re.sub(r'[^\w.,:; -]', '', L.get('solo', '')); total = len(solo(sueltos)) if sueltos else len(tareas(T))
    oracle = max(0.0, min(float(L.get('oracle', 0)), 200)); n = max(0 if oracle else 1, min(int(L.get('maquinas', 40)), total, 80))
    if oracle: n = min(n, 39)    # el lugar 40 es para la que recibe lo de Oracle
    # GitHub presta maquinas muy distintas (visto en 40: unas hacen un cuadro en 103 s, otras en 160 y otras en 212). Por eso los trabajos grandes
    # van en tres tandas, de pedazos grandes, medianos y chicos: segun se van liberando, las rapidas toman mas pedazos y ayudan a las lentas
    # (termina una cuarta parte antes que con un solo reparto parejo).
    github = [5] * n + [2] * n + [1] * n if total >= 5 * (n + oracle) and L.get('tandas', True) else [8] * n
    # Las de Oracle toman pedazos chicos de una cola, asi que se emparejan solas: unos 8 pedazos por maquina
    pesos = github + [3] * round(oracle * 8 / 3); vivos = sorted(set(duenos(total, pesos)))
    return pesos, [k for k in vivos if k < len(github)], [k for k in vivos if k >= len(github)], sueltos, total


def main():
    L = json.loads(Path('granja/LANZAR.json').read_text()); tj = L['trabajo']; T = json.loads(Path(tj).read_text())
    if not re.fullmatch(r'granja/trabajos/[\w.-]+/[\w.-]+\.json', tj): sys.exit(f'El trabajo tiene que estar en granja/trabajos/NOMBRE/: {tj}')
    pesos, github, oracle, sueltos, total = reparto(L, T)
    limpios = lambda lista, bien: ' '.join(x for x in lista if re.fullmatch(bien, x))
    for k, v in dict(trabajo=tj, carpeta=str(Path(tj).parent), partes=json.dumps(github), oracle=json.dumps(oracle), de=len(pesos), pesos=','.join(map(str, pesos)), solo=sueltos,
                     etiqueta=re.sub(r'[^\w-]', '', L['etiqueta']), entrega=re.sub(r'[^\w,]', '', L.get('entrega', 'ffv1')), aparte='si' if L.get('rama_aparte', True) else 'no',
                     paquetes=limpios(([f'bpy=={T["blender"]}'] if T.get('tipo') != 'comando' else []) + T.get('paquetes', []), r'[\w.\[\],=<>~!+-]+'),
                     librerias=limpios(T.get('librerias', []), r'[\w.+-]+')).items(): print(f'{k}={v}')
    print(f'{total} cuadros: {len(github)} pedazos para GitHub y {len(oracle)} para Oracle', file=sys.stderr)


if __name__ == '__main__': main()
