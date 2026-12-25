#!/usr/bin/env bash
# Deja lista una maquina de GitHub: las librerias que pide Blender y los paquetes de Python del trabajo (unos 20 segundos)
#   preparar.sh "bpy==5.3.1 otro-paquete" "librerias de Ubuntu de mas"
set -euo pipefail
LIBS="libxi6 libxkbcommon0 libxfixes3 libxxf86vm1 libgl1 libegl1 libsm6 libxrender1 ${2:-}"
sudo apt-get install -y -qq $LIBS > /dev/null 2>&1 || { sudo apt-get update -qq; sudo apt-get install -y -qq $LIBS > /dev/null; }
python3 -m pip install -q --break-system-packages uv
uv venv -q --python 3.13 /tmp/v
uv pip install -q --python /tmp/v $1 numpy opencv-python-headless imageio-ffmpeg OpenEXR
nproc; free -g | sed -n 2p; lscpu | grep 'Model name'
