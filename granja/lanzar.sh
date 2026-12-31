#!/usr/bin/env bash
# Lanza un trabajo que ya esta en granja/trabajos/NOMBRE/ y dice que corrida es
#   [ORACLE=6] lanzar.sh NOMBRE ETIQUETA ["01_chasis:1-3;02_ruedas:7"] [MAQUINAS] [ENTREGA]
# ORACLE es a cuantas maquinas de GitHub equivale lo que haya en Oracle; con MAQUINAS en 0 lo hace todo Oracle. La rama oracle/ETIQUETA les avisa a
# las funciones que esten de guardia (granja/oracle/funcion.py)
#   DEPOSITO=OTRA ORACLE=26 lanzar.sh NOMBRE ETIQUETA "" 0   une los pedazos que Oracle ya hizo con la etiqueta OTRA, sin volver a dibujarlos
set -euo pipefail
cd "$(dirname "$0")/.."
NOMBRE=$1; ETIQUETA=$2; SOLO=${3:-}; MAQUINAS=${4:-40}; ENTREGA=${5:-ffv1}
python3 - "granja/trabajos/$NOMBRE/trabajo.json" "$ETIQUETA" "$SOLO" "$MAQUINAS" "$ENTREGA" "${ORACLE:-0}" <<'PY'
import json, os, sys, time
trabajo, etiqueta, solo, maquinas, entrega, oracle = sys.argv[1:]
json.load(open(trabajo))
# La hora hace que cada lanzamiento sea un cambio, aunque se repita igual
open('granja/LANZAR.json', 'w').write(json.dumps(dict(trabajo=trabajo, maquinas=int(maquinas), oracle=float(oracle), etiqueta=etiqueta, solo=solo, entrega=entrega, rama_aparte=True, hora=int(time.time())), ensure_ascii=False) + '\n')
if os.environ.get('DEPOSITO'):
    p = 'granja/oracle/prestados.json'; d = json.load(open(p)) if os.path.exists(p) else {}; d[etiqueta] = os.environ['DEPOSITO']; json.dump(d, open(p, 'w'), indent=0)
PY
python3 granja/plan.py > /dev/null
if git ls-remote --exit-code origin "refs/heads/parar/$ETIQUETA" > /dev/null; then echo "La etiqueta $ETIQUETA esta frenada: usa otra"; exit 1; fi
git add granja/LANZAR.json "granja/trabajos/$NOMBRE"; [ -z "${DEPOSITO:-}" ] || git add granja/oracle/prestados.json
git commit -q -m "Render: $NOMBRE ($ETIQUETA)" ${COAUTOR:+-m "$COAUTOR"}
# Si otro hilo lanzo algo en este momento, este lanzamiento queda encima del suyo: los dos se hacen
for I in 1 2 3 4 5; do git push -q origin HEAD:main 2> /dev/null && break; [ "$I" = 5 ] && { echo "No se pudo subir a GitHub"; exit 1; }; git pull -q --rebase --autostash -X theirs origin main; done
REPO=$(git remote get-url origin | sed -E 's|.*[:/]([^/]+/[^/]+)$|\1|; s|\.git$||'); SHA=$(git rev-parse HEAD)
[ "${ORACLE:-0}" = 0 ] || [ -n "${DEPOSITO:-}" ] || { git push -q origin "HEAD:refs/heads/oracle/$ETIQUETA"; echo "Las funciones de Oracle que esten de guardia ya lo ven. Para una sola: funcion.py $ETIQUETA $SHA"; }
for _ in $(seq 15); do
  ID=$(gh api "repos/$REPO/actions/runs?head_sha=$SHA" --jq '[.workflow_runs[] | select(.path | endswith("granja.yml"))][0].id // empty')
  [ -n "$ID" ] && { echo "Corrida $ID: https://github.com/$REPO/actions/runs/$ID"; exit 0; }; sleep 2
done
echo "Se subio, pero GitHub todavia no abre la corrida: mirar https://github.com/$REPO/actions"
