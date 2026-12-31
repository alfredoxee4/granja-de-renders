#!/bin/bash
# junta.sh ETIQUETA CARPETA : baja una entrega y saca los cuadros en /root/w/cg/CARPETA
. /root/w/venv/bin/activate; cd /home/claude/granja-de-renders; rm -rf /root/w/cg/raw_$1; mkdir -p /root/w/cg/raw_$1 /root/w/cg/$2; granja/recoger.sh $1 /root/w/cg/raw_$1 >/dev/null; for m in /root/w/cg/raw_$1/*.mov; do python granja/juntar.py sacar "$m" /root/w/cg/$2 | tail -1; done; ls /root/w/cg/$2 | sed -n '1p;$p'; ls /root/w/cg/$2 | wc -l
