#!/usr/bin/env bash
# Obrero para una computadora de la nube de Claude, donde cada orden puede durar 10 minutos como mucho.
# Se repite la MISMA orden hasta que diga «me faltan 0»:   bash nube.sh TRABAJO.json PARTE DE SALIDA
set -euo pipefail
TRABAJO=$1; PARTE=$2; DE=$3; SALIDA=$4
[ -x /tmp/v/bin/python ] || { uv venv -q --python 3.13 /tmp/v && uv pip install -q --python /tmp/v bpy==5.3.1 numpy opencv-python-headless imageio-ffmpeg OpenEXR; }
/tmp/v/bin/python "$(dirname "$0")/obrero.py" "$TRABAJO" --parte "$PARTE" --de "$DE" --maquina "nube_$PARTE" --minutos 9 --salida "$SALIDA" 2>&1 | grep -v -i -E 'cuew|hipew|Read blend' | tail -12
