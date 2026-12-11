#!/usr/bin/env bash
# Smoke case for the production round (run 9): the same arguments as `SMOKE=1 job.slurm`, run with
# simulation/mesoscale/mesocnt/forest.py. A 4 x 4 forest of (10,10) tubes, 200 nm tall (1,600 nodes),
# relaxed 50 ps, one load-unload cycle to 20 % strain over 0.5 ns each way, and a 20 ps NVE energy check.
# Physically too fast to mean much; it checks the build, the input and the speed per node-step.
#   On the runner: LMP=/path/to/lmp bash run_smoke.sh            (writes smoke/smoke.json, smoke/log.lammps)
#   On ORC:        sbatch --array=0 --time=00:30:00 --export=ALL,SMOKE=1 job.slurm
# Compare "peak_stress_MPa", "nve_check" and "node_steps_per_s" with the committed smoke/smoke.json (README.md).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
export LMP=${LMP:-lmp}
export MESOCNT_POT=${MESOCNT_POT:-$HOME/potentials/C_10_10.mesocnt}
[ -f "$MESOCNT_POT" ] || { mkdir -p "$(dirname "$MESOCNT_POT")"; curl -sSL -o "$MESOCNT_POT" https://download.lammps.org/potentials/C_10_10.mesocnt; }
PY=${PY:-python3}
WORK=${TMPDIR:-/tmp}/mesocnt_smoke
"$PY" "$HERE/../../mesoscale/mesocnt/forest.py" --nx 4 --ny 4 --pitch 200 --height 2000 --amp 30 --seed 1 \
  --relax-ps 50 --load-ns 0.5 --nve-ps 20 --np "${NP:-1}" --work "$WORK" --out "$HERE/smoke/smoke.json"
cp "$WORK/log.lammps" "$HERE/smoke/log.lammps"
grep -E "^Loop time|Performance" "$HERE/smoke/log.lammps" | tail -4
