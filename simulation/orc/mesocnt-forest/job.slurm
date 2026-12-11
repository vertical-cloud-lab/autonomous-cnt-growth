#!/bin/bash
# BYU ORC: mesoscale compression of CNT forests, production round (run 9 of the simulation wave).
# LAMMPS pair/bond/angle_style mesocnt (MESONT), (10,10) tubes, built and validated in
# simulation/mesoscale/ (validation: tube-tube adhesion, cantilever, Euler, axial, wavy-tube compliance).
#
# Each array task: one forest of 16 x 16 tubes, 1 um tall (128,256 nodes), relaxed 1 ns at 10 K, then
# one flat-punch load-unload cycle to 30 % strain over 20 ns each way (strain rate 1.5e7 /s, damped
# Langevin dynamics, 10 fs steps). Grid: 4 pitches (100, 150, 200, 300 A: 1.0e12 to 1.1e11 tubes/cm2)
# x 3 waviness amplitudes (20, 40, 80 A) x 3 seeds = 36 tasks (0-35); tasks 36-39 are the checks:
# half and double rate, 300 K, and a 32 x 32 forest (4x the nodes; give it 24 h).
#
# Sizing (runner, 2026-12-11, simulation/mesoscale/out/forest/*.json "node_steps_per_s"): 2.4 to 3.6
# million node-steps/s per core. At 32 ranks and 70 % parallel efficiency, about 67 million/s: 128,256
# nodes x 4.1 million steps = 5.3e11 node-steps, about 2.2 h per task, so 6 h requested; about 70
# core-hours per task and about 3,100 core-hours for the round (36 + 4 tasks).
#
# Before production:
#   1. bash build_lammps.sh               (patched LAMMPS stable 30 Sep 2026 and the potential file)
#   2. sbatch --array=0 --time=00:30:00 --export=ALL,SMOKE=1 job.slurm   (or bash run_smoke.sh)
#      compare node_steps_per_s in the smoke JSON with smoke/smoke.json from the runner; a factor of 2
#      lower per core stops the hand-off (POC-S3).
#   3. `sinfo` for the partitions, then `sbatch --test-only job.slurm`.
#SBATCH --job-name=mesocnt-forest
#SBATCH --partition=m12
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --array=0-39
#SBATCH --output=mesocnt_%A_%a.out

set -euo pipefail
REPO=${REPO:-$SLURM_SUBMIT_DIR/../../..}            # repository root (job submitted from this folder)
export LMP=${LMP:-$HOME/opt/lammps-run9/bin/lmp}     # from build_lammps.sh
export MESOCNT_POT=${MESOCNT_POT:-$HOME/potentials/C_10_10.mesocnt}
export MPIRUN=srun MPIRUN_ARGS="" OMP_NUM_THREADS=1
PY=${PY:-python3}                                    # needs numpy (a venv with numpy, scipy)
FOREST=$REPO/simulation/mesoscale/mesocnt/forest.py

PITCHES=(100 150 200 300); AMPS=(20 40 80); SEEDS=(101 102 103)
i=$SLURM_ARRAY_TASK_ID
EXTRA=""; NX=16; T=10
if [ "$i" -lt 36 ]; then
  P=${PITCHES[$((i / 9))]}; A=${AMPS[$(((i / 3) % 3))]}; S=${SEEDS[$((i % 3))]}; TAG=p${P}_a${A}_s${S}
else
  P=200; A=40; S=101
  case $i in
    36) EXTRA="--rate-factor 0.5"; TAG=p200_a40_s101_rate0.5 ;;   # 40 ns each way: give it 12 h
    37) EXTRA="--rate-factor 2.0"; TAG=p200_a40_s101_rate2 ;;
    38) T=300; TAG=p200_a40_s101_T300 ;;
    39) NX=32; TAG=p200_a40_s101_32x32 ;;                        # 4x the nodes: give it 24 h
  esac
fi
if [ "${SMOKE:-0}" = 1 ]; then
  ARGS="--nx 4 --ny 4 --pitch 200 --height 2000 --amp 30 --seed 1 --relax-ps 50 --load-ns 0.5 --nve-ps 20"; TAG=smoke
else
  ARGS="--nx $NX --ny $NX --pitch $P --height 10000 --amp $A --wl-min 1500 --wl-max 4000 --seed $S \
        --T $T --relax-ps 1000 --max-strain 0.30 --load-ns 20 --bin-strain 0.001 --nve-ps 50 $EXTRA"
fi
OUT=$SLURM_SUBMIT_DIR/results/$(date +%Y-%m-%d)
mkdir -p "$OUT"
$PY "$FOREST" $ARGS --np "$SLURM_NTASKS" --work "${TMPDIR:-/tmp}/mesocnt_$TAG" --out "$OUT/$TAG.json"
# keep the relaxed and final frames for the record (small); the full trajectory stays on scratch
cp "${TMPDIR:-/tmp}/mesocnt_$TAG/relaxed.lammpstrj" "$OUT/${TAG}_relaxed.lammpstrj" 2>/dev/null || true
grep -E "^Loop time|Performance" "${TMPDIR:-/tmp}/mesocnt_$TAG/log.lammps" | tail -4
