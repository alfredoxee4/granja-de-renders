#!/usr/bin/env python3
"""Lee granja/LANZAR.json y le dice a GitHub cuantas maquinas abrir y que hace cada una (escribe clave=valor).

LANZAR.json:  {"trabajo": "granja/trabajos/prueba/trabajo.json", "maquinas": 40, "etiqueta": "prueba-1", "solo": "", "entrega": "ffv1"}
  solo      cuadros sueltos para repetir, por ejemplo "01_chasis:12-20,33;04_ruedas:7" (vacio = todo el trabajo)
  entrega   ffv1 (video sin perdida con transparencia), prores (ProRes 4444), cuadros (los archivos tal cual) o nada; se pueden pedir varios con coma
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from obrero import duenos, solo, tareas

L = json.loads(Path('granja/LANZAR.json').read_text()); tj = L['trabajo']; T = json.loads(Path(tj).read_text())
if not re.fullmatch(r'granja/trabajos/[\w.-]+/[\w.-]+\.json', tj): sys.exit(f'El trabajo tiene que estar en granja/trabajos/NOMBRE/: {tj}')
sueltos = re.sub(r'[^\w.,:; -]', '', L.get('solo', '')); total = len(solo(sueltos)) if sueltos else len(tareas(T))
n = max(1, min(int(L.get('maquinas', 40)), total, 80))
# GitHub presta maquinas muy distintas (visto en 40: unas hacen un cuadro en 103 s, otras en 160 y otras en 212). Por eso los trabajos grandes van
# en tres tandas, de pedazos grandes, medianos y chicos: segun se van liberando, las rapidas toman mas pedazos y ayudan a las lentas (termina
# una cuarta parte antes que con un solo reparto parejo).
pesos = [5] * n + [2] * n + [1] * n if total >= 5 * n and L.get('tandas', True) else []
partes = sorted(set(duenos(total, pesos or [1] * n)))
for k, v in dict(trabajo=tj, carpeta=str(Path(tj).parent), partes=json.dumps(partes), de=len(pesos) or n, pesos=','.join(map(str, pesos)), solo=sueltos, etiqueta=re.sub(r'[^\w-]', '', L['etiqueta']),
                 paquetes=' '.join(x for x in ([f'bpy=={T["blender"]}'] if T.get('tipo') != 'comando' else []) + T.get('paquetes', []) if re.fullmatch(r'[\w.\[\],=<>~!+-]+', x)), librerias=' '.join(x for x in T.get('librerias', []) if re.fullmatch(r'[\w.+-]+', x)), entrega=re.sub(r'[^\w,]', '', L.get('entrega', 'ffv1')), aparte='si' if L.get('rama_aparte', True) else 'no').items(): print(f'{k}={v}')
print(f'{total} cuadros entre {n} maquinas: {total / n:.1f} cada una, en {len(partes)} pedazos', file=sys.stderr)
