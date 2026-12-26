#!/usr/bin/env bash
# Trae la entrega de una etiqueta a una carpeta y une los archivos que vinieron en pedazos:   recoger.sh ETIQUETA CARPETA
set -euo pipefail
ETIQUETA=$1; mkdir -p "$2"; DESTINO=$(realpath "$2"); cd "$(dirname "$0")/.."
T=$(mktemp -d); git clone -q --depth 1 --single-branch -b "resultados/$ETIQUETA" "$(git remote get-url origin)" "$T/r"; rm -rf "$T/r/.git"
find "$T/r" -name '*.pedazo000' | while IFS= read -r p; do f=${p%.pedazo000}; cat "$f".pedazo* > "$f"; rm "$f".pedazo*; done
cp -r "$T/r/." "$DESTINO/"; rm -rf "$T"; du -sh "$DESTINO"/* | sed "s|$DESTINO/||"
echo "Al montarlo con ffmpeg: -r CUADROS_POR_SEGUNDO justo antes de cada -i escena.mkv (sin eso, overlay repite uno de cada tres)"
