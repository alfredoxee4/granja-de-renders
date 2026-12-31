#!/bin/bash
# lanza.sh N ETIQUETA [solo] : limpia sombras y manda la escena N a la granja
set -e; cd /home/claude/granja-de-renders; . /root/w/venv/bin/activate
N=$1; J=granja/trabajos/dinos-e$N; mkdir -p $J; git pull -q --ff-only origin main || true
python granja/sombras_limpias.py granja/trabajos/dinos/blend/e$N.blend $J/e$N.blend 2>/dev/null | tail -2
python - $N <<'P' 2>/dev/null
import bpy,sys,json
n=sys.argv[-1]; J=f'granja/trabajos/dinos-e{n}'; bpy.ops.wm.open_mainfile(filepath=f'{J}/e{n}.blend'); s=bpy.context.scene
json.dump(dict(nombre=f'dinos-e{n}',archivo=f'e{n}.blend',blender='5.3.1',formato='PNG',bits=8,fps=60,ancho=1080,alto=1920,muestras=32,semilla=7,escenas=[dict(escena=s.name,cuadros=f'{s.frame_start}-{s.frame_end}')]),open(f'{J}/trabajo.json','w'))
P
cat $J/trabajo.json; echo; ls -la $J; [ -n "$2" ] && granja/lanzar.sh dinos-e$N $2 "$3" $4
