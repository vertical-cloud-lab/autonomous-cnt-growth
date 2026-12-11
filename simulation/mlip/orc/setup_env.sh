#!/bin/bash
# Build run 11's GPU environments on BYU's ORC (login node), following byu-vcl's hpc/byu_rc/orc.sh:
# miniforge3, one conda env per MLIP family (their torch/e3nn pins conflict), CUDA 12.6 PyTorch wheels
# (the L40S nodes' 580 driver takes CUDA 12 or 13).
#   bash setup_env.sh            # all families
#   bash setup_env.sh deepmd     # one family
# Envs: mlip-deepmd (DeepCNT-22 + LAMMPS with the DeePMD plugin), mlip-mace, mlip-orb, mlip-sevenn,
# mlip-mattersim, mlip-grace. Model weights download on first use into ~/.cache (MACE, ORB, SevenNet,
# MatterSim, GRACE); DeepCNT-22 comes from Zenodo (fetch_models.sh).
set -euo pipefail
module load miniforge3
eval "$(conda shell.bash hook)"
export PIP_TIMEOUT=600 PIP_RETRIES=2
TORCH_INDEX=${TORCH_INDEX:-https://download.pytorch.org/whl/cu126}
mk() {  # name, pip packages...
  local name=mlip-$1; shift
  if [ -d "$HOME/.conda/envs/$name" ]; then echo "$name exists (conda env remove -n $name to rebuild)"; return; fi
  mamba create -y -q -n "$name" python=3.12
  conda activate "$name"
  python -m pip install -q --index-url "$TORCH_INDEX" torch
  python -m pip install -q "$@" ase numpy scipy matplotlib pandas
  python -c 'import torch; print("torch", torch.__version__, "CUDA", torch.version.cuda)'
  python -m pip freeze > "$HOME/cnt_hpc/mlip/freeze-$name.txt"
  conda deactivate
}
mkdir -p "$HOME/cnt_hpc/mlip"
want=${1:-all}
[ "$want" = all ] || [ "$want" = deepmd ] && mk deepmd "deepmd-kit[gpu,cu12,lmp]"
[ "$want" = all ] || [ "$want" = mace ] && mk mace mace-torch
[ "$want" = all ] || [ "$want" = orb ] && mk orb orb-models
[ "$want" = all ] || [ "$want" = sevenn ] && mk sevenn sevenn
[ "$want" = all ] || [ "$want" = mattersim ] && mk mattersim mattersim
[ "$want" = all ] || [ "$want" = grace ] && mk grace "tensorpotential[gpu]"
echo "done; record the freeze files in the results README"
