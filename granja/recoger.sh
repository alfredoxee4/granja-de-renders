#!/usr/bin/env bash
# Trae la entrega de una etiqueta a una carpeta y une los archivos que vinieron en pedazos:   recoger.sh ETIQUETA CARPETA
set -euo pipefail
ETIQUETA=$1; mkdir -p "$2"; DESTINO=$(realpath "$2"); cd "$(dirname "$0")/.."
T=$(mktemp -d); git clone -q --depth 1 --single-branch -b "resultados/$ETIQUETA" "$(git remote get-url origin)" "$T/r"; rm -rf "$T/r/.git"
find "$T/r" -name '*.pedazo000' | while IFS= read -r p; do f=${p%.pedazo000}; cat "$f".pedazo* > "$f"; rm "$f".pedazo*; done
# La carpeta compartida del proyecto no acepta archivos de mas de 500 MB. Un video mas pesado se deja en partes, cortado entre dos cuadros y sin
# volver a comprimirlo: puestas una tras otra son exactamente el mismo video. TOPE (en bytes) es para obligarlo en otra carpeta
case "$DESTINO/" in */project-files/*) TOPE=${TOPE:-480000000};; *) TOPE=${TOPE:-0};; esac
[ "$TOPE" = 0 ] || find "$T/r" -name '*.mov' -size +"${TOPE}c" | while IFS= read -r f; do
  CORTES=$(ffprobe -v error -select_streams v:0 -show_entries packet=size -of csv=p=0 "$f" | awk -v tope="$TOPE" '{ if (s + $1 > tope) { printf "%s%d", (n++ ? "," : ""), NR - 1; s = 0 }; s += $1 }')
  ffmpeg -v error -nostdin -i "$f" -map 0 -c copy -f segment -segment_frames "$CORTES" -segment_start_number 1 -reset_timestamps 1 "${f%.mov}_parte%d.mov"; rm "$f"
done
cp -r "$T/r/." "$DESTINO/"; rm -rf "$T"; du -sh "$DESTINO"/* | sed "s|$DESTINO/||"
