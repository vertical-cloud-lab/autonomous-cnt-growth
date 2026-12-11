#!/bin/bash
# Run bench_static.py for a list of models, one after another, each with its own environment.
#   bash run_static_queue.sh TESTS model1 model2 ...
cd "$(dirname "$0")"
TESTS=$1; shift
for m in "$@"; do
  env=$(python3 -c "import ast,sys;src=open('calculators.py').read();import re;print(re.search(r'\"'+re.escape(sys.argv[1])+r'\": \(\"(\w+)\"',src).group(1))" "$m")
  DEEPCNT_PB=$HOME/data/deepcnt22/deepcnt-22.pb timeout 5400 ~/mlenv/$env/bin/python -I bench_static.py --model "$m" --tests "$TESTS" > out/static/$m.log 2>&1
  echo "$(date -u +%H:%M:%S) $m exit $?"
done
