#!/bin/bash
# DeepCNT-22 (Hedman et al., Nat. Commun. 15, 4076 (2024)), CC BY-SA 4.0, from Zenodo record 10215578, checked
# against the sha256 run 11 recorded on the runner (2026-12-11). Login node (compute nodes have no internet).
# The DFT data set stays on the runner: the test-set benchmark ran there.
#   bash fetch_models.sh [DIR]          (default $MLIP_WORK/models)
set -euo pipefail
D=${1:-${MLIP_WORK:-$HOME/cnt_hpc/mlip}/models}
mkdir -p "$D" && cd "$D"
[ -f deepcnt-22.pb ] || curl -fsSL -o deepcnt-22.pb "https://zenodo.org/api/records/10215578/files/deepcnt-22.pb/content"
echo "20b47763648d273d212ba833dc25df39615a5fc0ede41cd3438cf4ba176ba0d8  deepcnt-22.pb" | sha256sum -c -
echo "DeepCNT-22 in ${D/#$HOME/\~}"
