#!/usr/bin/env bash
# Deja lista una maquina de GitHub: las librerias que pide Blender y Blender mismo como paquete de Python (unos 20 segundos)
set -euo pipefail
LIBS="libxi6 libxkbcommon0 libxfixes3 libxxf86vm1 libgl1 libegl1 libsm6 libxrender1"
sudo apt-get install -y -qq $LIBS > /dev/null 2>&1 || { sudo apt-get update -qq; sudo apt-get install -y -qq $LIBS > /dev/null; }
python3 -m pip install -q --break-system-packages uv
uv venv -q --python 3.13 /tmp/v
uv pip install -q --python /tmp/v "bpy==$1" numpy opencv-python-headless imageio-ffmpeg
nproc; free -g | sed -n 2p; lscpu | grep 'Model name'
