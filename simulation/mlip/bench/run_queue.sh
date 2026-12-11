#!/bin/bash
# Run one benchmark script for a list of models, each with its own environment.
#   bash run_queue.sh "bench_neb.py --reactions c2h2_cc" model1 model2 ...
cd "$(dirname "$0")"
CMD=$1; shift
SCRIPT=${CMD%% *}; ARGS=${CMD#"$SCRIPT"}
LOGDIR=out/$(basename "$SCRIPT" .py); mkdir -p "$LOGDIR"
for m in "$@"; do
  env=$(python3 -c "import re,sys;print(re.search(r'\"'+re.escape(sys.argv[1])+r'\": \(\"(\w+)\"',open('calculators.py').read()).group(1))" "$m")
  DEEPCNT_PB=$HOME/data/deepcnt22/deepcnt-22.pb timeout 5400 ~/mlenv/$env/bin/python -I $SCRIPT --model "$m" $ARGS > "$LOGDIR/$m.log" 2>&1
  echo "$(date -u +%H:%M:%S) $SCRIPT $m exit $?"
done
