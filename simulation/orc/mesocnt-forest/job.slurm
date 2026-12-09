#!/bin/bash
# BYU ORC: mesoscale compression of CNT forests (plan.md, model G), LAMMPS pair_style mesocnt.
# Array of 12 forests: 3 tube spacings (areal density) x 2 waviness amplitudes x 2 seeds; each a
# 16 x 16 array of (10,10) tubes, 2 um tall (25,856 nodes), relaxed 200,000 steps then compressed
# to 30 % strain over 2,000,000 steps (5 fs; 10 ns; strain rate about 3e7 /s, as fast as MD-type
# mesoscale studies run, far faster than an indenter: report rate dependence, don't hide it).
# Sizing from the runner smoke test (run_smoke.sh, 2026-12-09): about 170 knode-step/s on one core
# during compression -> 25,856 x 2.2e6 / (170e3 x 32 x 0.6) = about 5 h per forest; 12 h requested.
# Total about 12 x 32 x 5 = 2,000 core-hours.
#
# Run the smoke case first (sbatch --array=0 --time=00:30:00 --export=ALL,SMOKE=1 job.slurm) and
# compare with smoke/log.smoke from the runner. Check partitions with `sinfo`, then
# `sbatch --test-only job.slurm`.
#SBATCH --job-name=mesocnt-forest
#SBATCH --partition=m12
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --array=0-11
#SBATCH --output=mesocnt_%A_%a.out

set -euo pipefail
LMP=${LMP:-$HOME/venvs/lammps/bin/lmp}       # LAMMPS with the MESONT package (see reaxff job)
POT=${POT:-$HOME/potentials/C_10_10.mesocnt}
[ -f "$POT" ] || { mkdir -p "$(dirname "$POT")"; curl -sSL -o "$POT" https://download.lammps.org/potentials/C_10_10.mesocnt; }
PITCHES=(200 300 450)          # A: 2.5e11, 1.1e11, 4.9e10 tubes/cm2
AMPS=(20 60)                   # A: waviness amplitude
i=$SLURM_ARRAY_TASK_ID
PITCH=${PITCHES[$((i / 4))]}
AMP=${AMPS[$(((i / 2) % 2))]}
SEED=$((100 + i))
if [ "${SMOKE:-0}" = 1 ]; then NX=3; H=1000; NRELAX=1000; NPRESS=2000; else NX=16; H=20000; NRELAX=200000; NPRESS=2000000; fi
RUN=run_p${PITCH}_a${AMP}_s${SEED}
mkdir -p "$RUN" && cd "$RUN"
python ../build_forest.py --nx $NX --ny $NX --pitch $PITCH --height $H --amp $AMP --seed $SEED --out data.forest
export OMP_NUM_THREADS=1
srun "$LMP" -in ../in.mesocnt -var DATA data.forest -var POT "$POT" -var NRELAX $NRELAX \
     -var NPRESS $NPRESS -var STRAIN 0.30 -var SEED $SEED -log log.lammps
grep -E "^Loop time|Performance" log.lammps
