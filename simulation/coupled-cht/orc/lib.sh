#!/bin/bash
# Shared settings for the coupled-cht ORC jobs. Source from a job script: . "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
# Layout on ORC (CLAUDE.md, "BYU supercomputer"): ~/cnt_hpc/runs/<thread>-<run id>/{repo,work}, the repo being a
# worktree of ~/autonomous-cnt-growth at the run's commit; shared installs (the venv, the SIF) in ~/cnt_hpc/shared.
set -uo pipefail
: "${RUN_DIR:?set RUN_DIR to ~/cnt_hpc/runs/<thread>-<run id>}"
export REPO="$RUN_DIR/repo"
export CC_DIR="$REPO/simulation/coupled-cht"
export WORK="$RUN_DIR/work"
export CAMPAIGN=${CAMPAIGN:-cht1}
export SHARED="$HOME/cnt_hpc/shared"
export CHT_RUNNER=apptainer
# Apptainer is a module on ORC, not on the PATH of a login shell or a job (found 2026-12-14, apptainer 1.4.5);
# env_lock records its version and the module list
if ! command -v apptainer > /dev/null 2>&1; then
    set +u; module load apptainer > /dev/null 2>&1 || true; set -u
fi
export CHT_SIF=${CHT_SIF:-$SHARED/cht.sif}
export CHT_RUNS="$WORK/campaigns/$CAMPAIGN"     # one folder per case: run 11's pack.py treats each as a run
export PY=${PY:-$SHARED/venv-cht/bin/python}
export MLIP_WORK="$WORK"                         # the name run 11's provenance.py and pack.py read for the work root
export PIP_TIMEOUT=600 PIP_RETRIES=2
export OMP_NUM_THREADS=1
mkdir -p "$WORK" "$CHT_RUNS"

# run 11's provenance and packing tools (simulation/mlip/orc on claude/simulation-wave), unchanged; get_tools.sh
# extracts them at a pinned commit into orc/run11/
TOOLS="$CC_DIR/orc/run11"

prov() { "$PY" "$TOOLS/provenance.py" "$@"; }

# The environment lock: no times, ids or node names, so equal environments hash equal.
env_lock() {
    echo "# python"; "$PY" -m pip freeze 2>/dev/null
    echo "# apptainer"; apptainer --version 2>/dev/null
    echo "# image sha256"; sha256sum "$CHT_SIF" 2>/dev/null | cut -d' ' -f1
    echo "# image contents"
    apptainer exec --cleanenv "$CHT_SIF" bash -c 'source /usr/lib/openfoam/openfoam2412/etc/bashrc > /dev/null 2>&1;
        echo "OpenFOAM $WM_PROJECT_VERSION"; dpkg-query -W libprecice3 calculix-precice3 calculix-ccx libopenblas0-pthread 2>/dev/null;
        ls $FOAM_SITE_LIBBIN 2>/dev/null' 2>/dev/null
    echo "# modules"; (module list 2>&1 || true) | sed 1d
}

stamp() { date -u +%Y-%m-%dT%H:%M:%SZ; }
