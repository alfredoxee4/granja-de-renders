#!/usr/bin/env bash
# Deja lista una maquina con Ubuntu: las librerias que pide Blender y los paquetes de Python del trabajo (unos 20 segundos)
#   preparar.sh "bpy==5.3.1 otro-paquete" "librerias de Ubuntu de mas" [CARPETA]
set -euo pipefail
V=${3:-/tmp/v}
LIBS="libxi6 libxkbcommon0 libxfixes3 libxxf86vm1 libgl1 libegl1 libsm6 libxrender1 ${2:-}"
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_SUSPEND=1; APT="sudo -E apt-get -o DPkg::Lock::Timeout=300 -y -qq"
$APT install $LIBS > /dev/null 2>&1 || { $APT update; $APT install $LIBS > /dev/null; }
command -v uv > /dev/null || python3 -m pip install -q --break-system-packages uv 2> /dev/null || { curl -LsSf https://astral.sh/uv/install.sh | sudo -E env UV_INSTALL_DIR=/usr/local/bin INSTALLER_NO_MODIFY_PATH=1 sh > /dev/null 2>&1; }
uv venv -q --allow-existing --python 3.13 "$V"
uv pip install -q --python "$V" $1 numpy opencv-python-headless imageio-ffmpeg OpenEXR
nproc; free -g | sed -n 2p; lscpu | grep 'Model name'
