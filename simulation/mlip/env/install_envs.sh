#!/bin/bash
# Build one Python 3.12 virtual environment per MLIP family (their torch, e3nn and numpy pins
# conflict), CPU-only torch. Used on the GitHub runner for run 11 (2026-12-11).
#   bash install_envs.sh /path/to/envroot
# Each env's frozen package list is written next to this script as freeze-<name>.txt.
set -u
ROOT=${1:-$HOME/mlenv}
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PY:-/opt/hostedtoolcache/Python/3.12.16/x64/bin/python3.12}
export UV_HTTP_TIMEOUT=600 PIP_TIMEOUT=600 PIP_RETRIES=2
TORCH_IDX=https://download.pytorch.org/whl/cpu
mk() {  # name, extra packages...
  local name=$1; shift
  uv venv -q --python "$PY" "$ROOT/$name"
  VIRTUAL_ENV="$ROOT/$name" uv pip install -q --index-strategy unsafe-best-match \
      --extra-index-url "$TORCH_IDX" "$@" > "$ROOT/$name.install.log" 2>&1 \
    && echo "ok   $name" || { echo "FAIL $name (see $ROOT/$name.install.log)"; tail -5 "$ROOT/$name.install.log"; }
  VIRTUAL_ENV="$ROOT/$name" uv pip freeze > "$HERE/freeze-$name.txt" 2>/dev/null
}
mk mace     "torch==2.*" mace-torch ase matplotlib scipy pandas &
mk orb      "torch==2.*" orb-models ase matplotlib scipy pandas &
mk sevenn   "torch==2.*" sevenn ase matplotlib scipy pandas &
wait
mk mattersim "torch==2.*" mattersim ase matplotlib scipy pandas &
mk chgnet   "torch==2.*" chgnet ase matplotlib scipy pandas &
mk fairchem "torch==2.*" fairchem-core ase matplotlib scipy pandas &
wait
mk lammps   lammps ase numpy scipy matplotlib pandas &
mk grace    tensorpotential ase matplotlib scipy pandas &
wait
echo done
