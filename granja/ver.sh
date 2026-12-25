#!/usr/bin/env bash
# Como va una corrida (sin numero, la ultima):   ver.sh [CORRIDA]
set -euo pipefail
cd "$(dirname "$0")/.."
REPO=$(git remote get-url origin | sed -E 's|.*[:/]([^/]+/[^/]+)$|\1|; s|\.git$||')
ID=${1:-$(gh api "repos/$REPO/actions/workflows/granja.yml/runs?per_page=1" --jq '.workflow_runs[0].id')}
for p in 1 2 3; do gh api "repos/$REPO/actions/runs/$ID/jobs?per_page=100&page=$p" --jq '.jobs[] | [.name, .status, (.conclusion // ""), (.started_at // ""), (.completed_at // ""), .id] | @tsv'; done | python3 -c '
import sys, collections, datetime as d
f = [l.rstrip("\n").split("\t") for l in sys.stdin]; hora = lambda t: d.datetime.fromisoformat(t.replace("Z", "+00:00")); ahora = d.datetime.now(d.timezone.utc)
m = [x for x in f if x[0].startswith("maquina")]; c = collections.Counter(x[2] or x[1] for x in m); print(f"Corrida {sys.argv[1]}: " + ", ".join(f"{v} {k}" for k, v in c.items()))
dur = sorted((hora(x[4]) - hora(x[3])).total_seconds() / 60 for x in m if x[4] and x[2] == "success")
if dur: print(f"Minutos por maquina terminada: la mas rapida {dur[0]:.1f}, la del medio {dur[len(dur) // 2]:.1f}, la mas lenta {dur[-1]:.1f}")
corren = [(ahora - hora(x[3])).total_seconds() / 60 for x in m if x[1] == "in_progress" and x[3]]
if corren: print(f"La que lleva mas tiempo corriendo: {max(corren):.1f} min")
for x in f:
    if x[2] in ("failure", "cancelled", "timed_out") or x[0] == "juntar": print("  ", x[0], x[2] or x[1], "registro:", x[5])
' "$ID"
