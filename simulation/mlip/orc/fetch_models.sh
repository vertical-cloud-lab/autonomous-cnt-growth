#!/bin/bash
# DeepCNT-22 (Hedman et al., Nat. Commun. 15, 4076 (2024)), CC BY-SA 4.0, from Zenodo record 10215578,
# checked against the sha256 recorded by run 11 on the runner (2026-12-11).
set -euo pipefail
D=${1:-$HOME/cnt_hpc/mlip/models}
mkdir -p "$D" && cd "$D"
curl -fsSL -o deepcnt-22.pb "https://zenodo.org/api/records/10215578/files/deepcnt-22.pb/content"
curl -fsSL -o dataset.zip "https://zenodo.org/api/records/10215578/files/dataset.zip/content"
sha256sum -c - <<SUMS
20b47763648d273d212ba833dc25df39615a5fc0ede41cd3438cf4ba176ba0d8  deepcnt-22.pb
e93f64b80749cf58b730db87399df683ba4e69b4ac93df7af4e1ae375323e3b5  dataset.zip
SUMS
unzip -o -q dataset.zip -d deepcnt22-data
echo "models in ${D/#$HOME/\~}"
