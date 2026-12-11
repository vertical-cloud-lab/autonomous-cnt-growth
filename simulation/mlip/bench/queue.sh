#!/bin/bash
# Run one benchmark script for a list of models, one after another, each in its own environment and on
# one CPU thread (several queues share the runner's 4 vCPUs). Logs are appended, not overwritten.
#   bash queue.sh <logname> "<script.py> [args]" model1 model2 ...
# A model may carry its own extra arguments after a colon: "7net-0:--stride 2".
cd "$(dirname "$0")"
NAME=$1; CMD=$2; shift 2
SCRIPT=${CMD%% *}; ARGS=${CMD#"$SCRIPT"}
LOGDIR=out/$(basename "$SCRIPT" .py); mkdir -p "$LOGDIR"
export OMP_NUM_THREADS=${THREADS:-1} MKL_NUM_THREADS=${THREADS:-1} OPENBLAS_NUM_THREADS=${THREADS:-1} \
       TF_NUM_INTRAOP_THREADS=${THREADS:-1} TF_NUM_INTEROP_THREADS=1 \
       DP_INTRA_OP_PARALLELISM_THREADS=${THREADS:-1} DP_INTER_OP_PARALLELISM_THREADS=1 \
       TF_CPP_MIN_LOG_LEVEL=2 DEEPCNT_PB=$HOME/data/deepcnt22/deepcnt-22.pb
for spec in "$@"; do
  m=${spec%%:*}; extra=""; [ "$spec" != "$m" ] && extra=${spec#*:}
  env=$(python3 -c "import re,sys;print(re.search(r'\"'+re.escape(sys.argv[1])+r'\": \(\"(\w+)\"',open('calculators.py').read()).group(1))" "$m")
  echo "$(date -u +%H:%M:%S) start $SCRIPT $m $ARGS $extra" >> "out/queue_$NAME.log"
  { echo "=== $(date -u +%FT%TZ) $SCRIPT --model $m $ARGS $extra (threads ${THREADS:-1})";
    timeout ${TLIM:-10800} ~/mlenv/$env/bin/python -I $SCRIPT --model "$m" $ARGS $extra; echo "exit $?"; } >> "$LOGDIR/$m.log" 2>&1
  echo "$(date -u +%H:%M:%S) end   $SCRIPT $m exit $(tail -1 "$LOGDIR/$m.log")" >> "out/queue_$NAME.log"
done
