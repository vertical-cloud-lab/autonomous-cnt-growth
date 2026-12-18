#!/usr/bin/env bash
# Rerun every Run 7 (carbon infiltration) step in order, from this folder, with the Python in $PY
# (default: python). About 55 min on the 4-vCPU runner. Each step prints its own summary; the run
# times go to out/run_all_times.txt.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python}
: > out/run_all_times.txt
step() {
  local t0=$SECONDS
  echo "== $*"
  "$PY" "$@" > /dev/null
  echo "$* : $((SECONDS - t0)) s" | tee -a out/run_all_times.txt
}
step gas_props.py --check --json out/gas_props_check.json
step validate.py
step validate_published.py
step calibrate_byu.py --gamma 0.001
step calibrate_byu.py --gamma 2.5e-5 --tag _gamma2.5e-5
step calibrate_byu.py --gamma 5e-6 --tag _gamma5e-6
step run_cases.py
step uncertainty.py --n 1000 --seed 7
step diffusivity_check.py
step kinetics_check.py
step balance_inference.py
step precursor_chem.py
step alt_precursor.py
step map_tortuosity.py
step thiele_history.py
step stano_check.py
step preheat_residence.py
step fig_validation.py
if [ "${ANIMATE:-0}" = "1" ]; then step animate.py; fi
