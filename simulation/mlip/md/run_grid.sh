#!/bin/bash
# Carbon-supply grid on the runner (resume run): DeepCNT-22, Fe55, 60 C atoms added at k = 4, 2, 1, 0.5 per ps,
# Nose-Hoover chain, one thread per process.   bash run_grid.sh <T> <seed> [k list]
cd "$(dirname "$0")"
T=$1; SEED=$2; shift 2; KS=${*:-"4 2 1 0.5"}
export OMP_NUM_THREADS=1 TF_NUM_INTRAOP_THREADS=1 TF_NUM_INTEROP_THREADS=1 DP_INTRA_OP_PARALLELISM_THREADS=1 \
       DP_INTER_OP_PARALLELISM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2 DEEPCNT_PB=$HOME/data/deepcnt22/deepcnt-22.pb
mkdir -p out/logs
for k in $KS; do
  iv=$(python3 -c "print(1/$k)")
  echo "$(date -u +%H:%M:%S) start T=$T k=$k seed=$SEED" >> out/logs/grid.log
  ~/mlenv/deepmd/bin/python -I csupply.py --model deepcnt-22 --T "$T" --interval-ps "$iv" --nadd 60 --seed "$SEED" \
      --frame-ps 1 >> "out/logs/csupply_T${T}_k${k}_s${SEED}.log" 2>&1
  echo "$(date -u +%H:%M:%S) end   T=$T k=$k seed=$SEED exit $?" >> out/logs/grid.log
done
