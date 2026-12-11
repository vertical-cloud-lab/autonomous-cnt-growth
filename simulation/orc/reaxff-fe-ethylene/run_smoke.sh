#!/usr/bin/env bash
# Smoke case for the ReaxFF jobs (run 8): fetch the force field (pinned, SHA-256 checked), build the
# base system (seed 1), and run 1 ps of particle equilibration plus 2 ps with the gas at 1073 K.
# Runs on the GitHub runner or an ORC node (smoke.slurm). Compare with smoke/ committed here:
#   - the step-0 potential energy (deterministic for the same LAMMPS build and force field: must
#     agree to 1e-6 relative; a mismatch means a different force field or LAMMPS version),
#   - "Performance" (katom-step/s per core; production is sized from the runner's value),
#   - species.out keeps 56 C and 152 H (no atoms lost) and the Fe stays at 1073 K on average.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
LMP=${LMP:-lmp}
PY=${PY:-python3}
bash "$HERE/../../md/ffields/fetch_ffields.sh" "$HERE/ffields" > /dev/null
OUT=${SMOKE_DIR:-smoke}
mkdir -p "$HERE/$OUT" && cd "$HERE/$OUT"
"$PY" "$HERE/build_system.py" --radius 6.0 --box 34 --n-c2h4 28 --n-h2 20 --seed 1 --out data.fe_c2h4
OMP_NUM_THREADS=1 "$LMP" -in "$HERE/in.reaxff" -var FFIELD "$HERE/ffields/ffield.reax.2016X5.CHFe" -var T 1073 \
  -var SEED 4930532 -var NEQ 4000 -var NSTEPS 8000 -var DUMPEVERY 4000 -var SPECEVERY 200 \
  -log log.smoke -screen none
grep -E "^Loop time|Performance" log.smoke
awk '/^ +Step/{getline; print "step-0 PotEng (kcal/mol):", $6; exit}' log.smoke
tail -n 1 species.out
