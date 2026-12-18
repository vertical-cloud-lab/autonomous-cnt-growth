#!/bin/bash
# One-time setup on an ORC login node (or as a short job), after the run's worktree exists:
#   RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> bash $RUN_DIR/repo/simulation/coupled-cht/orc/setup.sh
# 1. run 11's provenance and pack tools at their pinned commit (get_tools.sh);
# 2. the Python environment in ~/cnt_hpc/shared/venv-cht (numpy, scipy, gmsh, cantera, trimesh, embreex);
# 3. the solver image ~/cnt_hpc/shared/cht.sif: built from cht.def if Apptainer may build here (--fakeroot), or
#    converted from the runner's Docker image (cnt-cht.tar.zst, copied over the session's ssh connection; see
#    README.md, "The solver image");
# 4. the coarse meshes the base and sweep lists use, and orc/specs/*.jsonl.
. "$(dirname "$0")/lib.sh"
set -e
bash "$CC_DIR/orc/get_tools.sh"
mkdir -p "$SHARED"
if [ ! -x "$PY" ]; then
    module load python/3.12 2>/dev/null || module load python 2>/dev/null || true
    python3 -m venv "$SHARED/venv-cht"
    "$PY" -m pip install -q --upgrade pip
    "$PY" -m pip install -q "numpy<2.3" scipy gmsh==4.13.1 cantera==3.2.0 trimesh embreex
fi
"$PY" -c "import numpy, scipy, gmsh, cantera, trimesh; print('python ok', cantera.__version__, gmsh.__version__)"
if [ ! -f "$CHT_SIF" ]; then
    if [ -f "$SHARED/cnt-cht.tar.zst" ]; then
        zstd -dc "$SHARED/cnt-cht.tar.zst" > "$SHARED/cnt-cht.tar"
        apptainer build "$CHT_SIF" "docker-archive://$SHARED/cnt-cht.tar" && rm -f "$SHARED/cnt-cht.tar"
    else
        apptainer build --fakeroot "$CHT_SIF" "$CC_DIR/orc/cht.def"
    fi
fi
apptainer exec --cleanenv "$CHT_SIF" bash -c 'source /usr/lib/openfoam/openfoam2412/etc/bashrc > /dev/null 2>&1;
    which chtMultiRegionSimpleFoam ccx_preCICE && ls $FOAM_SITE_LIBBIN/libpreciceAdapterFunctionObject.so'
cd "$CC_DIR"
for m in "coarse_bare --bare" "coarse"; do
    set -- $m
    [ -f "out/mesh/$1/cell.msh" ] || "$PY" mesh/make_mesh.py --level coarse ${2:-} > "$WORK/mesh_$1.log" 2>&1
done
"$PY" orc/specs.py
"$PY" chem/mechanisms.py creck > "$WORK/mech.log" 2>&1 || echo "CRECK fetch failed; see $WORK/mech.log"
echo "setup done $(stamp)"
