#!/usr/bin/env bash
# Smoke case: a 3 x 3 forest, 100 nm tall, relaxed 1,000 steps and compressed over 2,000 steps
# (far too fast to mean anything physically; it checks the input and measures cost per node-step).
set -euo pipefail
cd "$(dirname "$0")"
LMP=${LMP:-lmp}
PY=${PY:-python}
POT=${POT:-/tmp/C_10_10.mesocnt}
[ -f "$POT" ] || curl -sSL -o "$POT" https://download.lammps.org/potentials/C_10_10.mesocnt
mkdir -p smoke && cd smoke
$PY ../build_forest.py --nx 3 --ny 3 --pitch 300 --height 1000 --seed 1 --out data.forest
OMP_NUM_THREADS=1 $LMP -in ../in.mesocnt -var DATA data.forest -var POT "$POT" -var NRELAX 1000 \
  -var NPRESS 2000 -log log.smoke > stdout.smoke
grep -E "^Loop time|Performance" log.smoke
