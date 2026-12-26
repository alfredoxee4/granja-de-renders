#!/usr/bin/env bash
# Deja una maquina con Ubuntu trabajando para la granja. Lo llama el arranque que pone oracle.sh; necesita /etc/granja.env con GRANJA_SUBIR y GRANJA_LEER
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_SUSPEND=1 HOME=/root
bash /opt/granja/repo/granja/preparar.sh "bpy==5.3.1" "" /opt/granja/base
cat > /etc/systemd/system/granja.service <<'X'
[Unit]
After=network-online.target
Wants=network-online.target
[Service]
EnvironmentFile=/etc/granja.env
Environment=HOME=/root PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin
ExecStartPre=-/usr/bin/git -C /opt/granja/repo pull -q
ExecStart=/opt/granja/base/bin/python /opt/granja/repo/granja/oracle/ayudante.py
Restart=always
RestartSec=10
[Install]
WantedBy=multi-user.target
X
systemctl daemon-reload; systemctl enable --now granja
