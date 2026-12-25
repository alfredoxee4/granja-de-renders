#!/usr/bin/env python3
"""Lee granja/LANZAR.json y le dice a GitHub cuantas maquinas abrir y que hace cada una (escribe clave=valor).

LANZAR.json:  {"trabajo": "granja/trabajos/prueba/trabajo.json", "maquinas": 40, "etiqueta": "prueba-1", "solo": "", "entrega": "ffv1"}
  solo      cuadros sueltos para repetir, por ejemplo "01_chasis:12-20,33;04_ruedas:7" (vacio = todo el trabajo)
  entrega   ffv1 (video sin perdida con transparencia), prores (ProRes 4444), cuadros (los archivos tal cual) o nada; se pueden pedir varios con coma
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from obrero import solo, tareas

L = json.loads(Path('granja/LANZAR.json').read_text()); tj = L['trabajo']; T = json.loads(Path(tj).read_text())
if not re.fullmatch(r'granja/trabajos/[\w.-]+/[\w.-]+\.json', tj): sys.exit(f'El trabajo tiene que estar en granja/trabajos/NOMBRE/: {tj}')
sueltos = re.sub(r'[^\w.,:; -]', '', L.get('solo', '')); total = len(solo(sueltos)) if sueltos else len(tareas(T))
n = max(1, min(int(L.get('maquinas', 40)), total, 128))
# La mitad de las maquinas de GitHub sale 1,5 veces mas lenta que la otra. En los trabajos grandes van dos tandas: n pedazos grandes y, segun
# se van liberando maquinas, n chicos. Asi las rapidas ayudan a las lentas (termina un 15 % antes que con un solo reparto parejo).
pesos = [5] * n + [1] * n if total >= 10 * n and L.get('dos_tandas', True) else []; partes = len(pesos) or n
for k, v in dict(trabajo=tj, carpeta=str(Path(tj).parent), partes=json.dumps(list(range(partes))), de=partes, pesos=','.join(map(str, pesos)), solo=sueltos, etiqueta=re.sub(r'[^\w-]', '', L['etiqueta']),
                 paquetes=' '.join(x for x in ([f'bpy=={T["blender"]}'] if T.get('tipo') != 'comando' else []) + T.get('paquetes', []) if re.fullmatch(r'[\w.\[\],=<>~!+-]+', x)), librerias=' '.join(x for x in T.get('librerias', []) if re.fullmatch(r'[\w.+-]+', x)), entrega=re.sub(r'[^\w,]', '', L.get('entrega', 'ffv1')), aparte='si' if L.get('rama_aparte', True) else 'no').items(): print(f'{k}={v}')
print(f'{total} cuadros entre {n} maquinas: {total / n:.1f} cada una, en {partes} pedazos', file=sys.stderr)
