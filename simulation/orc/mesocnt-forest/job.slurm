#!/bin/bash
# BYU ORC: mesoscale compression of CNT forests (run 9 of the simulation wave), two phases.
# LAMMPS pair/bond/angle_style mesocnt (MESONT), (10,10) tubes, built and validated in
# simulation/mesoscale/ (V1 to V5) with run 9's patch to angle_mesocnt (build_lammps.sh).
#
# Why two phases: on the runner the punch loading was rate-dominated. Same 4 x 4 forest, 200 nm tall:
# peak stress 1.67 MPa with 10 ps damping at 5 m/s, 0.80 MPa with 600 ps damping, 0.24 MPa at a quarter
# of the speed. With near-critical damping (100 nm tubes, 150 ps), the mean stress over 1 to 2 % strain
# is within 4 % of its extrapolated quasi-static value at 0.125 m/s, and a held-out 64 ns case matched
# the extrapolation to 0.04 %. The 200 nm tubes kinked at every slow rate and came in at 0.77 times the
# 100 nm series scaled by height squared, but on 16 tubes a second seed moved the 100 nm mean by 32 %, so
# each height gets its own series on 256 tubes and two tasks repeat with a second seed
# (simulation/mesoscale/out/forest/rate_series.json).
#
#   PHASE=1 (tasks 0-10): rate convergence on 16 x 16 forests, pitch 200 A, waviness 40 A, loading only, to
#     2.5 % strain (the measure is the mean stress over 1 to 2 %): 200 nm at 600 ps damping in 12.5, 50
#     and 200 ns (tasks 0-2: 0.4, 0.1 and 0.025 m/s); 100 nm at 150 ps damping in 3.125, 12.5 and 50 ns
#     (3-5: 0.8, 0.2 and 0.05 m/s); task 6 repeats task 1 with a 20 fs timestep and an NVE check (would
#     halve the cost of phase 2). Tasks 7-8: 8 x 8 forests at 200 nm, 200 and 800 ns (0.025 and 0.00625
#     m/s), because the runner's 200 nm series was not converged at 0.078 m/s. Tasks 9-10 repeat tasks 2
#     and 5 with seed 102 (the runner's 16-tube forests differed by up to 32 % between seeds). About 270
#     core-hours at the runner's speed (tasks 2 and 9 about 2.2 h each, task 8 about 3 h); kinks slowed the
#     runner's slowest 200 nm case fourfold, so allow about 1,100.
#   PHASE=2 (tasks 0-13): production at 200 nm, 600 ps damping, 10 % strain in LOAD_NS (default 200 ns,
#     0.1 m/s; 4 times the chosen phase 1 loading time), pitch 100, 150, 200, 300 A x 3 seeds (0-11), then
#     32 x 32 tubes (12) and 300 K (13). About 2,300 core-hours at the runner's speed (4.3 h per task, 17 h
#     for task 12); set --time from phase 1's measured speed, since kinks can make it four times that.
#
# Sizing: runner speed 2.4 to 3.6 million node-steps/s per core; at 32 ranks and 70 % parallel
# efficiency about 67 million/s. A 16 x 16 forest at 200 nm is 25,856 nodes. After kinks formed, the
# runner's slowest 200 nm case ran at 0.8 instead of about 3 million node-steps/s. A task cut by its time limit
# keeps its curve (USR1 trap below; README step 6).
#
# Before either phase:
#   1. bash build_lammps.sh               (patched LAMMPS stable 30 Sep 2026 and the potential file)
#   2. sbatch --array=0 --time=00:30:00 --export=ALL,SMOKE=1 job.slurm   (or bash run_smoke.sh)
#      compare with smoke/smoke.json (README.md lists the checks); a factor of 2 lower speed per core stops it.
#   3. `sinfo` for the partitions, then `sbatch --test-only job.slurm`.
# Phase 1: sbatch --array=0-6,9-10 --time=12:00:00 --export=ALL,PHASE=1 job.slurm
#          sbatch --array=7-8 --time=24:00:00 --export=ALL,PHASE=1 job.slurm
# Phase 2: sbatch --array=0-13 --time=<from phase 1's speed> --export=ALL,PHASE=2,LOAD_NS=<from phase 1> job.slurm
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
#SBATCH --signal=B:USR1@600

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
  BASE="$COMMON --pitch 200 --seed 101 --max-strain 0.025 --bin-strain 0.0005 --no-unload"
  case $i in
    0) ARGS="$BASE $H200 --load-ns 12.5"; TAG=rate_h200_t12.5 ;;
    1) ARGS="$BASE $H200 --load-ns 50";   TAG=rate_h200_t50 ;;
    2) ARGS="$BASE $H200 --load-ns 200";  TAG=rate_h200_t200 ;;        # about 2.2 h; 9 h if kinks slow it
    3) ARGS="$BASE $H100 --load-ns 3.125"; TAG=rate_h100_t3.1 ;;
    4) ARGS="$BASE $H100 --load-ns 12.5"; TAG=rate_h100_t12.5 ;;
    5) ARGS="$BASE $H100 --load-ns 50";   TAG=rate_h100_t50 ;;
    6) ARGS="$BASE $H200 --load-ns 50 --dt 0.020 --nve-ps 50"; TAG=rate_h200_t50_dt20 ;;
    # 8 x 8 extension of the 200 nm series (submit with --time=24:00:00): task 7 repeats task 2's speed
    # (size check), task 8 is four times slower (0.00625 m/s), where the runner's fit puts convergence
    7) ARGS="$BASE $H200 --nx 8 --ny 8 --load-ns 200"; TAG=rate_h200_t200_8x8 ;;
    8) ARGS="$BASE $H200 --nx 8 --ny 8 --load-ns 800"; TAG=rate_h200_t800_8x8 ;;  # about 3 h; 12 h if kinks slow it
    # tasks 2 and 5 with a second seed (the later --seed wins): realization spread at 256 tubes
    9) ARGS="$BASE $H200 --load-ns 200 --seed 102"; TAG=rate_h200_t200_s102 ;;
    10) ARGS="$BASE $H100 --load-ns 50 --seed 102"; TAG=rate_h100_t50_s102 ;;
    *) echo "phase 1 has tasks 0-10"; exit 0 ;;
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
WORK="${TMPDIR:-/tmp}/mesocnt_$TAG"
# Ten minutes before the time limit Slurm sends USR1 (--signal above): keep the curve so far, which is what
# forest.py --analyze-only needs to finish a cut-off task (README, step 6). The work directory may be wiped.
save_work() {
  mkdir -p "$OUT/${TAG}_work"
  for f in h0.txt load.txt unload.txt nve.txt log.lammps; do
    [ -f "$WORK/$f" ] && cp "$WORK/$f" "$OUT/${TAG}_work/"
  done
  echo "time limit near: curve saved to $OUT/${TAG}_work; finish with:"
  echo "  $PY $FOREST $ARGS --work $OUT/${TAG}_work --out $OUT/$TAG.json --analyze-only"
}
trap 'save_work; exit 143' USR1
$PY "$FOREST" $ARGS --np "$SLURM_NTASKS" --work "$WORK" --out "$OUT/$TAG.json" &
wait $!
# keep the relaxed frame for the record (small); the full trajectory stays on scratch
cp "$WORK/relaxed.lammpstrj" "$OUT/${TAG}_relaxed.lammpstrj" 2>/dev/null || true
grep -E "^Loop time|Performance" "$WORK/log.lammps" | tail -4
