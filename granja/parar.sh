#!/usr/bin/env bash
# Frena un lanzamiento que ya no hace falta: sus maquinas se sueltan en menos de un minuto.   parar.sh ETIQUETA
set -euo pipefail
cd "$(dirname "$0")/.."
git push -q origin "HEAD:refs/heads/parar/$1"; echo "Frenado: $1. Para volver a lanzar, mejor con otra etiqueta."
