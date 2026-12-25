#!/usr/bin/env bash
# Sube la entrega al repositorio (desde la nube de Claude no se pueden bajar los «artifacts» de GitHub, pero si una rama).
#   guardar.sh CARPETA ETIQUETA RAMA si|no     si = en una rama aparte, resultados/ETIQUETA, que se borra cuando ya no haga falta
set -euo pipefail
DE=$(realpath "$1"); ETIQUETA=$2; RAMA=$3; APARTE=$4
# GitHub no acepta archivos de mas de 100 MB: los grandes van en pedazos que se unen con «cat»
find "$DE" -type f -size +90M -print0 | while IFS= read -r -d '' f; do split -b 90M -d -a 3 "$f" "$f.pedazo"; rm "$f"; done
git config user.name "github-actions[bot]"; git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
if [ "$APARTE" = si ]; then
  URL=$(git remote get-url origin); CLAVE=$(git config --get-regexp 'http\..*\.extraheader' | head -1 | cut -d' ' -f2-)
  T=$(mktemp -d); cd "$T"; git init -q -b "resultados/$ETIQUETA"; git remote add origin "$URL"; git config http.https://github.com/.extraheader "$CLAVE"
  git config user.name "github-actions[bot]"; git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
  DESTINO=.; RAMA="resultados/$ETIQUETA"; NUEVA=--force
else DESTINO="granja/entregas/$ETIQUETA"; mkdir -p "$DESTINO"; NUEVA=; fi
# Cada envio lleva menos de 1 GB
LLEVA=0; subir() { git diff --cached --quiet && return 0; git commit -q -m "Entrega $ETIQUETA"; for i in 1 2 3 4; do git push -q $NUEVA origin "HEAD:refs/heads/$RAMA" && { LLEVA=0; return 0; }; sleep $((2 ** i)); [ -n "$NUEVA" ] || git pull -q --rebase origin "$RAMA"; done; return 1; }
while IFS= read -r f; do
  mkdir -p "$DESTINO/$(dirname "$f")"; cp "$DE/$f" "$DESTINO/$f"; git add --sparse -f "$DESTINO/$f" 2>/dev/null || git add -f "$DESTINO/$f"
  LLEVA=$((LLEVA + $(stat -c %s "$DE/$f"))); if [ "$LLEVA" -gt 900000000 ]; then subir; fi
done < <(cd "$DE" && find . -type f | sed 's|^\./||' | sort)
subir; echo "Entrega en la rama $RAMA, carpeta $DESTINO: $(du -sh "$DE" | cut -f1)"
