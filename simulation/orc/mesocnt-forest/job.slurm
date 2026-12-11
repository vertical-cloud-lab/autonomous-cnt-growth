#!/bin/bash
# BYU ORC: mesoscale compression of CNT forests (run 9 of the simulation wave), two phases.
# LAMMPS pair/bond/angle_style mesocnt (MESONT), (10,10) tubes, built and validated in
# simulation/mesoscale/ (V1 to V5) with run 9's patch to angle_mesocnt (build_lammps.sh).
#
# Why two phases: on the runner the punch loading was rate-dominated. Same 4 x 4 forest, 200 nm tall:
# peak stress 1.67 MPa with 10 ps damping at 5 m/s, 0.80 MPa with 600 ps damping, 0.22 MPa at a quarter
# of the speed. With near-critical damping (100 nm tubes, 150 ps), the mean stress over 1 to 2 % strain
# is within 4 % of its extrapolated quasi-static value at 0.125 m/s, but the peak needs about 0.035 m/s
# (simulation/mesoscale/out/forest/rate_series.json). Relaxation times grow as height squared.
#
#   PHASE=1 (tasks 0-6): rate convergence on 16 x 16 forests, pitch 200 A, waviness 40 A, to 5 % strain:
#     200 nm at 600 ps damping, 5 % in 25, 100 and 400 ns (tasks 0-2); 100 nm at 150 ps damping, 5 % in
#     6.25, 25 and 100 ns (3-5); task 6 repeats task 1 with a 20 fs timestep and an NVE check (would halve
#     the cost of phase 2). About 435 core-hours; task 2 needs about 9 h.
#   PHASE=2 (tasks 0-13): production at 200 nm, 600 ps damping, 10 % strain in LOAD_NS (default 200 ns,
#     0.1 m/s; set it from phase 1), pitch 100, 150, 200, 300 A x 3 seeds (0-11), then 32 x 32 tubes
#     (12; give it 24 h) and 300 K (13). About 2,300 core-hours.
#
# Sizing: runner speed 2.4 to 3.6 million node-steps/s per core; at 32 ranks and 70 % parallel
# efficiency about 67 million/s. A 16 x 16 forest at 200 nm is 25,856 nodes.
#
# Before either phase:
#   1. bash build_lammps.sh               (patched LAMMPS stable 30 Sep 2026 and the potential file)
#   2. sbatch --array=0 --time=00:30:00 --export=ALL,SMOKE=1 job.slurm   (or bash run_smoke.sh)
#      compare with smoke/smoke.json (README.md lists the checks); a factor of 2 lower speed per core stops it.
#   3. `sinfo` for the partitions, then `sbatch --test-only job.slurm`.
# Phase 1: sbatch --array=0-6 --time=12:00:00 --export=ALL,PHASE=1 job.slurm
# Phase 2: sbatch --array=0-13 --export=ALL,PHASE=2,LOAD_NS=<from phase 1> job.slurm
#SBATCH --job-name=mesocnt-forest
#SBATCH --partition=m12
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --array=0-13
#SBATCH --output=mesocnt_%A_%a.out

set -euo pipefail
REPO=${REPO:-$SLURM_SUBMIT_DIR/../../..}            # repository root (job submitted from this folder)
export LMP=${LMP:-$HOME/opt/lammps-run9/bin/lmp}     # from build_lammps.sh
export MESOCNT_POT=${MESOCNT_POT:-$HOME/potentials/C_10_10.mesocnt}
export MPIRUN=srun MPIRUN_ARGS="" OMP_NUM_THREADS=1
PY=${PY:-python3}                                    # needs numpy only
FOREST=$REPO/simulation/mesoscale/mesocnt/forest.py
i=$SLURM_ARRAY_TASK_ID
PHASE=${PHASE:-1}
COMMON="--nx 16 --ny 16 --amp 40 --wl-min 1000 --wl-max 3000 --jitter 0.15 --T 10"

if [ "${SMOKE:-0}" = 1 ]; then
  ARGS="--nx 4 --ny 4 --pitch 200 --height 2000 --amp 30 --seed 1 --relax-ps 50 --load-ns 0.5 --nve-ps 20"; TAG=smoke
elif [ "$PHASE" = 1 ]; then
  H200="--height 2000 --damp-ps 600 --relax-damp-ps 600 --relax-ps 3000"
  H100="--height 1000 --damp-ps 150 --relax-damp-ps 150 --relax-ps 1000"
  BASE="$COMMON --pitch 200 --seed 101 --max-strain 0.05 --bin-strain 0.0005"
  case $i in
    0) ARGS="$BASE $H200 --load-ns 25";  TAG=rate_h200_t25 ;;
    1) ARGS="$BASE $H200 --load-ns 100"; TAG=rate_h200_t100 ;;
    2) ARGS="$BASE $H200 --load-ns 400"; TAG=rate_h200_t400 ;;          # about 9 h
    3) ARGS="$BASE $H100 --load-ns 6.25"; TAG=rate_h100_t6 ;;
    4) ARGS="$BASE $H100 --load-ns 25";  TAG=rate_h100_t25 ;;
    5) ARGS="$BASE $H100 --load-ns 100"; TAG=rate_h100_t100 ;;
    6) ARGS="$BASE $H200 --load-ns 100 --dt 0.020 --nve-ps 50"; TAG=rate_h200_t100_dt20 ;;
    *) echo "phase 1 has tasks 0-6"; exit 0 ;;
  esac
else
  LOAD_NS=${LOAD_NS:-200}
  PITCHES=(100 150 200 300); SEEDS=(101 102 103)
  P2="$COMMON --height 2000 --damp-ps 600 --relax-damp-ps 600 --relax-ps 3000 --max-strain 0.10 --bin-strain 0.001 --load-ns $LOAD_NS"
  if [ "$i" -lt 12 ]; then
    P=${PITCHES[$((i / 3))]}; S=${SEEDS[$((i % 3))]}
    ARGS="$P2 --pitch $P --seed $S --nve-ps 50"; TAG=p${P}_s${S}
  else
    case $i in
      12) ARGS="$P2 --pitch 200 --seed 101 --nx 32 --ny 32"; TAG=p200_s101_32x32 ;;   # 4x the nodes: 24 h
      13) ARGS="$P2 --pitch 200 --seed 101 --T 300"; TAG=p200_s101_T300 ;;
      *) echo "phase 2 has tasks 0-13"; exit 0 ;;
    esac
  fi
fi
OUT=$SLURM_SUBMIT_DIR/results/$(date +%Y-%m-%d)
mkdir -p "$OUT"
$PY "$FOREST" $ARGS --np "$SLURM_NTASKS" --work "${TMPDIR:-/tmp}/mesocnt_$TAG" --out "$OUT/$TAG.json"
# keep the relaxed frame for the record (small); the full trajectory stays on scratch
cp "${TMPDIR:-/tmp}/mesocnt_$TAG/relaxed.lammpstrj" "$OUT/${TAG}_relaxed.lammpstrj" 2>/dev/null || true
grep -E "^Loop time|Performance" "${TMPDIR:-/tmp}/mesocnt_$TAG/log.lammps" | tail -4
