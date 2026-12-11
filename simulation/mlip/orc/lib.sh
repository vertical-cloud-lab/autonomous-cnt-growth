# Shared by run 11's sbatch scripts on ORC (sourced after REPO is set):
#   source "$REPO/simulation/mlip/orc/lib.sh"; mlip_paths
# Paths and the campaign directory, the conda environments, the environment lock, the provenance calls
# (provenance.py) and the time left in the allocation. CLAUDE.md, "ORC provenance and data retention", says what
# each job must keep; README.md, "Data kept", says what these scripts keep and at which cadence.

mlip_paths() {  # M (this folder's parent), W (work directory on ORC), C (this campaign's directory)
    M=$REPO/simulation/mlip
    W=${MLIP_WORK:-$HOME/cnt_hpc/mlip}
    CAMPAIGN=${CAMPAIGN:-prod1}
    C=$W/campaigns/$CAMPAIGN
    export REPO MLIP_WORK="$W" CAMPAIGN
    export PYTHONDONTWRITEBYTECODE=1   # no __pycache__ in run directories: a .pyc holds the source's absolute path
    PROV=(python3 -I "$M/orc/provenance.py")
}

conda_on() { module load miniforge3; eval "$(conda shell.bash hook)"; }

hms() { printf '%02d:%02d:%02d' $(($1 / 3600)) $(($1 % 3600 / 60)) $(($1 % 60)); }

time_left_s() {  # seconds left in this allocation: Slurm's end time, else squeue's %L, else 24 h
    local now l d=0 h=0 m=0 s=0
    now=$(date +%s)
    if [ -n "${SLURM_JOB_END_TIME:-}" ]; then echo $((SLURM_JOB_END_TIME - now)); return; fi
    l=$(squeue -h -j "${SLURM_JOB_ID:-0}" -o %L 2> /dev/null | tail -n 1 | tr -d ' ')
    case "$l" in
    *-*) d=${l%%-*}; l=${l#*-} ;;
    esac
    case "$l" in
    *:*:*) IFS=: read -r h m s <<< "$l" ;;
    *:*) IFS=: read -r m s <<< "$l" ;;
    [0-9]*) s=$l ;;
    *) echo 86400; return ;;
    esac
    echo $(((10#$d * 24 + 10#$h) * 3600 + 10#$m * 60 + 10#$s))
}

env_lock() {  # FILE: the active environment's lock. No times, job ids or node names, so equal environments
    #           hash equal; the job, node and times go in PROVENANCE.json
    local out=$1
    {
        echo "# environment lock, written by simulation/mlip/orc/lib.sh env_lock"
        echo "## conda environment: ${CONDA_DEFAULT_ENV:-none}"
        echo "## python"
        python -c 'import platform, sys; print(sys.version.split()[0], platform.machine())' 2>&1
        echo "## pip freeze --all"
        python -m pip freeze --all 2> /dev/null | LC_ALL=C sort
        echo "## conda list --explicit"
        conda list --explicit 2> /dev/null | grep -v '^#' || echo "not a conda environment"
        echo "## module list"
        { module -t list 2>&1 || true; } | grep -v -e '^Currently Loaded' -e '^$' | LC_ALL=C sort
        echo "## gpu (nvidia-smi: model, memory, driver; CUDA version the driver supports)"
        if command -v nvidia-smi > /dev/null 2>&1 && nvidia-smi -L > /dev/null 2>&1; then
            nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2> /dev/null | LC_ALL=C sort -u
            nvidia-smi 2> /dev/null | grep -o 'CUDA Version: [0-9.]*' | head -n 1
        else
            echo "none"
        fi
        echo "## CUDA and libraries the environment was built with"
        CUDA_VISIBLE_DEVICES="" TF_CPP_MIN_LOG_LEVEL=3 python -I - << 'PY' 2> /dev/null
import importlib
def v(name, f):
    try:
        m = importlib.import_module(name)
        print(f(m))
    except Exception as e:  # noqa: BLE001 (not in this environment)
        print(f"{name}: not importable ({type(e).__name__})")
v("torch", lambda m: f"torch {m.__version__} cuda {m.version.cuda} cudnn {m.backends.cudnn.version()}")
v("tensorflow", lambda m: "tensorflow {} cuda {} cudnn {}".format(
    m.__version__, m.sysconfig.get_build_info().get("cuda_version"), m.sysconfig.get_build_info().get("cudnn_version")))
v("deepmd", lambda m: f"deepmd-kit {m.__version__}")
v("lammps", lambda m: f"lammps (python module) {getattr(m, '__version__', '?')}")
v("ase", lambda m: f"ase {m.__version__}")
PY
        echo "## os"
        uname -srm
        ldd --version 2> /dev/null | head -n 1
    } > "$out"
}

batch_script() {  # the script as Slurm ran it, else the repo copy (MLIP_SCRIPT)
    local f
    f=$(mktemp)
    if [ -n "${SLURM_JOB_ID:-}" ] && scontrol write batch_script "$SLURM_JOB_ID" "$f" > /dev/null 2>&1 && [ -s "$f" ]; then
        echo "$f"
    else
        rm -f "$f"
        echo "${MLIP_SCRIPT:-}"
    fi
}

prov_begin() {  # RUN JOB [provenance.py begin options]: open this job's segment in RUN
    local run=$1 job=$2 lock script
    shift 2
    lock=$(mktemp)
    env_lock "$lock"
    script=$(batch_script)
    "${PROV[@]}" begin "$run" --job "$job" --campaign "$CAMPAIGN" --lock "$lock" ${script:+--script "$script"} "$@"
    rm -f "$lock"
    case "$script" in /tmp/*) rm -f "$script" ;; esac
}

prov_run() {  # RUN COMMAND...: record the command line in RUN's segment, then run it
    local run=$1
    shift
    "${PROV[@]}" cmd "$run" -- "$@"
    "$@"
}

prov_end() {  # RUN EXIT STATE [provenance.py end options]: close the segment, hash inputs and outputs
    local run=$1 rc=$2 st=$3
    shift 3
    "${PROV[@]}" end "$run" --exit "$rc" --state "$st" "$@"
}

prov_lock() {  # RUN NAME: the active conda environment's lock, added to RUN's open segment under NAME
    local lock
    lock=$(mktemp)
    env_lock "$lock"
    "${PROV[@]}" lock "$1" --lock "$lock" --name "$2"
    rm -f "$lock"
}
