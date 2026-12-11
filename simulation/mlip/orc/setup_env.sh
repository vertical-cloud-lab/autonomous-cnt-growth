#!/bin/bash
# Run 11's GPU environments on ORC, on a login node (compute nodes have no internet), after byu-vcl's
# hpc/byu_rc/orc.sh: miniforge3 and one conda environment per MLIP family, because their torch, e3nn and
# TensorFlow pins conflict. The package versions are the ones the runner benchmarked (../env/freeze-*.txt), with
# two exceptions:
#   - torch: 2.15.0 has CUDA wheels only for CUDA 13.2, newer than the L40S nodes' 580 driver (CUDA 13.0), so the
#     torch families get 2.14.1 from the CUDA 12.6 index, the build byu-vcl's GPU smoke test ran on these nodes;
#   - DeePMD: deepmd-kit 3.2.1's own GPU extras (on ORC pip resolved TensorFlow 2.21.0, the runner's version, with
#     the CUDA 12.9 libraries, 2026-12-11) and the LAMMPS build it was compiled against, 2025.7.22.2.
# J0's energy check against the runner's values (energy_check.py) is what shows these changes do not matter.
#   bash setup_env.sh                       deepmd orb grace sevenn mace
#   bash setup_env.sh mattersim chgnet      others, one family per argument
# Each environment's pip freeze goes to $MLIP_WORK/env/ (orc_mlip.sh pack smoke brings them back).
set -euo pipefail
module load miniforge3
eval "$(conda shell.bash hook)"
export PIP_TIMEOUT=600 PIP_RETRIES=2
TORCH_INDEX=${TORCH_INDEX:-https://download.pytorch.org/whl/cu126}
TORCH_SPEC=${TORCH_SPEC:-torch==2.14.1}
W=${MLIP_WORK:-$HOME/cnt_hpc/mlip}
mkdir -p "$W/env"
mk() {  # family, pip requirements
  local fam=$1 name=mlip-$1; shift
  if [ -d "$HOME/.conda/envs/$name" ]; then echo "$name exists (conda env remove -n $name to rebuild)"; return 0; fi
  echo "$(date -u +%H:%M:%S) building $name"
  mamba create -y -q -n "$name" python=3.12 > /dev/null
  conda activate "$name"
  case $fam in
    deepmd | grace) ;;   # TensorFlow families
    *) python -m pip install -q --index-url "$TORCH_INDEX" "$TORCH_SPEC" ;;
  esac
  python -m pip install -q "$@" ase==3.30.0 numpy scipy
  python -m pip freeze > "$W/env/freeze-$name.txt"
  echo "$(date -u +%H:%M:%S) $name: $(grep -iE '^(torch|tensorflow|deepmd-kit|lammps|mace-torch|orb-models|sevenn|tensorpotential|mattersim|chgnet)==' \
      "$W/env/freeze-$name.txt" | tr '\n' ' ')"
  conda deactivate
}
for fam in ${*:-deepmd orb grace sevenn mace}; do
  case $fam in
    deepmd) mk deepmd "deepmd-kit[gpu,cu12,lmp]==3.2.1" "lammps[mpi]==2025.7.22.2.0" "mpich==5.0.2" ;;
    grace) mk grace "tensorpotential==0.6.2.2" "tensorflow[and-cuda]==2.21.0" ;;
    orb) mk orb "orb-models==0.7.0" ;;
    sevenn) mk sevenn "sevenn==0.13.0" "e3nn==0.6.0" "torch-geometric==2.8.1" ;;
    mace) mk mace "mace-torch==0.3.17" "e3nn==0.4.4" ;;
    mattersim) mk mattersim "mattersim==1.2.5" "e3nn==0.6.0" "torch-geometric==2.8.1" ;;
    chgnet) mk chgnet "chgnet==0.4.2" ;;
    *) echo "unknown family $fam (deepmd grace orb sevenn mace mattersim chgnet)"; exit 1 ;;
  esac
done
