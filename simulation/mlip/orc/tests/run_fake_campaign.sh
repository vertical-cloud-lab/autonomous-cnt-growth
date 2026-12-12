#!/bin/bash
# Run 11's whole ORC production round on the GitHub runner, with a fake Slurm (fakeslurm.py) and tiny CPU jobs:
#   bash simulation/mlip/orc/tests/run_fake_campaign.sh [FAKE_DIR (default /tmp/fakeorc)]
#
# 1. gate passes: orc_mlip.sh submit production; the fake scheduler runs j1a, j3, j1x, the J1 check, j1b, j1c
#    (two segments: the first stops on its time limit and the second continues from the restart file) and j2;
#    every run directory gets PROVENANCE.json.
# 2. gate fails: orc_mlip.sh submit gated with a check that cannot pass; j1b, j1c (both segments) and j2 are
#    cancelled by Slurm (DependencyNeverSatisfied) and never run.
# 3. a crashed j1a task (campaign crash-test): the check still runs (afterany) and says why; the gated jobs are
#    cancelled.
# 4. pack and fetch over a fake `ssh orc` and `scp`: scrubbed bundles, MANIFEST.csv, sha256 checks, small files,
#    age-encrypted artifact slots (to two test keys standing in for the ORC-data and transcript keys, so the test
#    can decrypt with each), MANIFEST.csv.age in each slot, plain Box and OneDrive copies through stand-in pages,
#    DATA.md; private strings planted in a Slurm log (a username and a full hostname) must not reach any bundle.
#    tests/test_fetch_copies.sh covers the copies in more detail without the ML environments (2026-12-12).
#
# Needs the runner's environments from run 11 (MLENV, default /tmp/mlenv: deepmd/ with deepmd-kit and LAMMPS, orb/
# with orb-models), DeepCNT-22 (DEEPCNT_PB_SRC, default /tmp/r11models/deepcnt-22.pb), age, age-keygen and zstd.
# Prints PASS/FAIL per check and writes FAKE_DIR/report.md; exit 1 if any check failed.
set -uo pipefail
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ORC="$(dirname "$T")"
REPO_DIR="$(git -C "$ORC" rev-parse --show-toplevel)"
FAKE="${1:-/tmp/fakeorc}"
MLENV="${MLENV:-/tmp/mlenv}"
PB_SRC="${DEEPCNT_PB_SRC:-/tmp/r11models/deepcnt-22.pb}"
# ONLY_FETCH=1 reruns section 4 on the campaign a full run left in FAKE_DIR
case "$FAKE" in /tmp/?*) ;; *) echo "FAKE_DIR must be under /tmp"; exit 2 ;; esac
if [ -z "${ONLY_FETCH:-}" ]; then
    rm -rf "$FAKE"
    mkdir -p "$FAKE/bin" "$FAKE/home/cnt_hpc/mlip/models" "$FAKE/slurm"
    ln -s "$REPO_DIR" "$FAKE/home/autonomous-cnt-growth"
    cp "$PB_SRC" "$FAKE/home/cnt_hpc/mlip/models/deepcnt-22.pb"
else
    rm -rf "$FAKE/home/cnt_hpc/mlip/fetch" "$FAKE/results" "$FAKE/outbox" "$FAKE/runner-tmp" \
        "$FAKE/home/cnt_hpc/mlip/campaigns/prod-test/MANIFEST.csv"
fi

# ------------------------------------------------------------------------------------------------------ shims
for c in sbatch squeue sacct scontrol scancel; do
    printf '#!/bin/bash\nexec python3 %q %s "$@"\n' "$T/fakeslurm.py" "$c" > "$FAKE/bin/$c"
done
# module: says who loaded what on which host, as a real one may (the private strings pack must scrub)
cat > "$FAKE/bin/module" <<'EOF'
#!/bin/bash
case "$*" in *list*) echo "miniforge3/24.11 (loaded by fakeorcuser on fakenode1.rc.byu.edu)" >&2 ;;
*) echo "module $*: loaded by fakeorcuser on fakenode1.rc.byu.edu" >&2 ;; esac
EOF
cat > "$FAKE/bin/conda" <<EOF
#!/bin/bash
# fake conda: the hook defines a conda function that switches PATH between the runner's environments
if [ "\$1 \$2" = "shell.bash hook" ]; then
cat <<'HOOK'
conda() {
    case "\$1" in
    activate) case "\$2" in mlip-deepmd) e=deepmd ;; *) e=orb ;; esac
              export CONDA_DEFAULT_ENV="\$2" PATH="$MLENV/\$e/bin:\$FAKE_PATH0" ;;
    deactivate) unset CONDA_DEFAULT_ENV; export PATH="\$FAKE_PATH0" ;;
    list) echo "fake conda: no explicit list (\$CONDA_DEFAULT_ENV)" ;;
    esac
    return 0
}
HOOK
fi
EOF
printf '#!/bin/bash\nexit 1\n' > "$FAKE/bin/nvidia-smi"
printf '#!/bin/bash\necho "fake quota for fakeorcuser: 1 GB of 2 TB"\n' > "$FAKE/bin/orcquota"
cat > "$FAKE/bin/ssh" <<EOF
#!/bin/bash
# fake ssh orc: -O check succeeds; a command runs here as the fake ORC user in the fake home
[ "\$1" = -O ] && exit 0
shift
cd "$FAKE/home" && HOME="$FAKE/home" USER=fakeorcuser bash -c "\$*"
EOF
cat > "$FAKE/bin/scp" <<EOF
#!/bin/bash
# fake scp -q orc:REL DEST, REL relative to the fake ORC home
a=(); for x in "\$@"; do [ "\$x" = -q ] || a+=("\$x"); done
src="\${a[0]#orc:}"; case "\$src" in /*) ;; *) src="$FAKE/home/\$src" ;; esac
cp "\$src" "\${a[1]}"
EOF
chmod +x "$FAKE/bin/"*

export FAKESLURM_DIR="$FAKE/slurm" FAKE_PATH0="$FAKE/bin:$PATH" PATH="$FAKE/bin:$PATH"
export USER=fakeorcuser REPO="$FAKE/home/autonomous-cnt-growth" MLIP_WORK="$FAKE/home/cnt_hpc/mlip"
export DEVICE=cpu UCX_TLS=self,sm,tcp UCX_NET_DEVICES=lo OMPI_MCA_plm=isolated
export MLIP_PRIVATE="fakeorcuser,fakenode1.rc.byu.edu"
# tiny jobs: J1 at k = 5000 and 2500 per ns (a carbon atom every 100 or 200 steps), J2/J3/J1x a few fs
cat > "$FAKE/j1_runs_tiny.csv" <<'EOF'
set,T_K,k_per_ns,seed,nadd
j1a,1100,5000,101,3
j1a,1300,5000,101,3
j1b,1100,5000,102,3
j1c,1100,2500,103,16
EOF
export J1_RUNS="$FAKE/j1_runs_tiny.csv" TRAJEVERY=20 RESTARTEVERY=100 TIMEOUTEVERY=10 MARGIN_S=15
export TIME_J1A=00:05:00 TIME_J1B=00:05:00 TIME_J1C=00:01:00 TIME_J1C2=00:05:00 TIME_J2=00:10:00
export TIME_J3=00:10:00 TIME_J1X=00:10:00 TIME_J1CHECK=00:02:00
export ARRAY_J2=0-1 ARRAY_J3=2-3 ARRAY_J1X=0 XPICKS="orb-v3-c-inf-mpa:orb"
export NFE=13 NC2H4=2 NH2=2 BOX=12 PS=0.2 FRAMEPS=0.1
export MELT_TMIN=1000 MELT_TMAX=1100 MELT_DT=100 MELT_PS=0.06 MELT_SETTLE=0.015 MELT_RELAX=5
export XS_T="1100" XS_K="20" NADD_X=2 EQUIL_PS=0.02
export J1CHECK_ARGS="--nc 2 --tskip-ps 0 --ttol 0.5"
OM="bash $REPO/simulation/mlip/orc/orc_mlip.sh"
W="$MLIP_WORK"
python3 -I "$ORC/provenance.py" models "$W/models" --out "$W/models/models.json" > /dev/null

fails=0
REPORT="$FAKE/report.md"
[ -z "${ONLY_FETCH:-}" ] && echo "# Fake-Slurm test of the ORC production round ($(date -u +%Y-%m-%dT%H:%M:%SZ), commit $(git -C "$REPO_DIR" rev-parse --short HEAD))" > "$REPORT"
check() {  # NAME CONDITION...: PASS or FAIL, into the report
    local name=$1
    shift
    if "$@" > /dev/null 2>&1; then
        echo "PASS $name"; echo "- PASS: $name" >> "$REPORT"
    else
        echo "FAIL $name"; echo "- FAIL: $name" >> "$REPORT"; fails=$((fails + 1))
    fi
}
state_of() {  # CAMPAIGN WHAT: the Slurm states of that job's tasks, sorted and unique
    local jid
    jid=$(awk -F, -v w="$2" '$3 == w {print $4}' "$W/campaigns/$1/jobs.csv" | tail -n 1)
    python3 "$T/fakeslurm.py" sacct -X -n -P -j "$jid" -o State | sort -u | paste -sd' ' -
}
prov_state() { python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['state'])" "$1" 2> /dev/null; }
nsegs() { python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))['segments']))" "$1" 2> /dev/null; }

C1="$W/campaigns/prod-test"
if [ -z "${ONLY_FETCH:-}" ]; then
# ------------------------------------------------------------------------------------------ 1. the gate passes
echo "== 1. submit production (gate passes)"
export CAMPAIGN=prod-test
$OM submit production orb-v3-c-inf-mpa orb | tee "$FAKE/submit1.txt"
echo "## 1. Gate passes (campaign prod-test)" >> "$REPORT"
{ echo; echo '```'; $OM tree; echo '```'; } >> "$REPORT"
check "jobs.csv has the 8 submissions" test "$(($(wc -l < "$W/campaigns/prod-test/jobs.csv") - 1))" -eq 8
check "j1check afterany on j1a" grep -q ",j1check,[0-9]*,mlip-j1check,afterany:" "$W/campaigns/prod-test/jobs.csv"
for j in j1b j1c j2; do
    check "$j afterok on j1check" grep -qE ",$j,[0-9]+,mlip-$j[^,]*,afterok:" "$W/campaigns/prod-test/jobs.csv"
done
check "j1c-2 aftercorr on j1c" grep -q ",j1c-2,[0-9]*,mlip-j1c-2,aftercorr:" "$W/campaigns/prod-test/jobs.csv"
python3 "$T/fakeslurm.py" run 2>&1 | tee "$FAKE/sched1.txt" | grep -E "running|idle"
{ echo; echo "After the fake scheduler:"; echo; echo '```'; $OM tree; echo '```'; echo; } >> "$REPORT"
C1="$W/campaigns/prod-test"
for w in j1a j3 j1x-orb-v3-c-inf-mpa j1check j1b j1c j1c-2 j2; do
    check "$w COMPLETED" test "$(state_of prod-test "$w")" = COMPLETED
done
check "J1 check PASS" python3 -c "import json,sys; sys.exit(0 if json.load(open('$C1/check/j1a/check_j1a.json'))['pass'] else 1)"
for r in T1100_k5000_s101 T1300_k5000_s101 T1100_k5000_s102 T1100_k2500_s103; do
    check "j1/$r finished (PROVENANCE.json)" test "$(prov_state "$C1/j1/$r/PROVENANCE.json")" = finished
done
R=$C1/j1/T1100_k2500_s103
check "j1c run: two segments" test "$(nsegs "$R/PROVENANCE.json")" -eq 2
check "j1c run: segment 1 stopped on its time limit" grep -q "J1 STOPPED" "$R/lmp.out"
check "j1c run: segment 2 resumed from a restart file" python3 -c "import json,sys; s=json.load(open('$R/PROVENANCE.json'))['segments']; sys.exit(0 if s[1].get('resumed_from',{}).get('path','').startswith('run:restart.') and s[0]['state']=='stopped' else 1)"
check "j1c run: finished in segment 2" grep -q "J1 FINISHED" "$R/lmp.out"
check "j1c run: numbered restart files kept" test "$(find "$R" -name 'restart.[0-9]*' | wc -l)" -ge 3
check "j1c run: 1 ps trajectory kept" test -s "$R/traj_fine.lammpstrj"
check "every run directory has PROVENANCE.json" test "$(find "$C1" -name .prov -type d | wc -l)" -eq "$(find "$C1" -name PROVENANCE.json | wc -l)"
check "environment lock with its hash" python3 -c "import json,sys,glob; r=json.load(open('$C1/j1/T1100_k5000_s101/PROVENANCE.json')); sys.exit(0 if r['env_lock_sha256'] and glob.glob('$C1/j1/T1100_k5000_s101/env_lock-*.txt') else 1)"
check "no TF32 recorded" python3 -c "import json,sys; r=json.load(open('$C1/j1/T1100_k5000_s101/PROVENANCE.json')); sys.exit(0 if r['segments'][0]['settings']['NVIDIA_TF32_OVERRIDE']=='0' else 1)"
check "j2 frames kept (0.1 ps)" test "$(find "$C1/j2" -name '*.extxyz' | wc -l)" -ge 1
check "j3 runs finished" test "$(find "$C1/j3" -name done -path '*/.prov/*' | wc -l)" -eq 2

# ------------------------------------------------------------------------------------------- 2. the gate fails
echo "== 2. submit gated with a check that cannot pass"
J1CHECK_ARGS="--nc 2 --tskip-ps 0 --ttol 0.000001" $OM submit gated orb-v3-c-inf-mpa orb | tee "$FAKE/submit2.txt"
before=$(find "$C1" -name 'segment-*.json' | wc -l)
python3 "$T/fakeslurm.py" run 2>&1 | tee "$FAKE/sched2.txt" | grep -E "running|idle"
echo "## 2. Gate fails (same campaign, a temperature tolerance no run can meet)" >> "$REPORT"
{ echo; echo '```'; $OM tree; echo '```'; echo; } >> "$REPORT"
jobs_after() { awk -F, -v w="$1" '$3 == w {print $4}' "$C1/jobs.csv" | tail -n 1; }
st_of_id() { python3 "$T/fakeslurm.py" sacct -X -n -P -j "$1" -o State | sort -u | paste -sd' ' -; }
check "check FAILED (exit 1)" test "$(st_of_id "$(jobs_after j1check)")" = FAILED
for w in j1b j1c j1c-2 j2; do
    check "$w cancelled, never ran" test "$(st_of_id "$(jobs_after "$w")")" = CANCELLED
done
check "no new run segments after the failed gate" test "$(find "$C1" -name 'segment-*.json' | wc -l)" -eq $((before + 1))
check "the check says why" grep -q "Why it failed" "$C1/check/j1a/check_j1a.md"

# --------------------------------------------------------------------------------------- 3. a crashed j1a task
echo "== 3. a j1a task that crashes"
export CAMPAIGN=crash-test
printf 'set,T_K,k_per_ns,seed,nadd\nj1a,1100,5000,101,3\nj1a,-5,5000,101,3\nj1b,1100,5000,102,3\nj1c,1100,2500,103,16\n' \
    > "$FAKE/j1_runs_crash.csv"
J1_RUNS="$FAKE/j1_runs_crash.csv" $OM submit j1a > /dev/null
J1_RUNS="$FAKE/j1_runs_crash.csv" $OM submit gated orb-v3-c-inf-mpa orb | tee "$FAKE/submit3.txt"
J1_RUNS="$FAKE/j1_runs_crash.csv" python3 "$T/fakeslurm.py" run 2>&1 | grep -E "running|idle"
C3="$W/campaigns/crash-test"
echo "## 3. A crashed j1a task (campaign crash-test)" >> "$REPORT"
{ echo; echo '```'; $OM tree; echo '```'; echo; } >> "$REPORT"
check "j1a has a FAILED task" sh -c "python3 '$T/fakeslurm.py' sacct -X -n -P -j $(awk -F, '$3 == "j1a" {print $4}' "$C3/jobs.csv") -o State | grep -q FAILED"
check "the check ran anyway (afterany) and failed" test -s "$C3/check/j1a/check_j1a.md"
check "the check names the crashed run" grep -q "T-5" "$C3/check/j1a/check_j1a.md"
for w in j1b j1c j2; do
    check "$w cancelled" test "$(state_of crash-test "$w")" = CANCELLED
done

fi   # ONLY_FETCH
# ---------------------------------------------------------------------------------------------- 4. pack, fetch
echo "== 4. pack and fetch prod-test"
export CAMPAIGN=prod-test
age-keygen -o "$FAKE/test.key" 2> /dev/null
age-keygen -o "$FAKE/test2.key" 2> /dev/null
export ORC_DATA_AGE_RECIPIENT="$(age-keygen -y "$FAKE/test.key")" CLAUDE_TRANSCRIPT_AGE_RECIPIENT="$(age-keygen -y "$FAKE/test2.key")"
export ORC_ARTIFACTS=1 PACK_MAX_BYTES=200000
export ORC_REPO_PATH="~/autonomous-cnt-growth" MLIP_RESULTS="$FAKE/results/prod-test" ORC_OUTBOX="$FAKE/outbox" \
    ORC_FETCH_TMP="$FAKE/runner-tmp"
(cd "$REPO_DIR" && HOME=/home/runner $OM fetch prod-test) 2>&1 | tee "$FAKE/fetch1.txt" | tail -n 30
B="$W/fetch/prod-test"
check "bundles made" test "$(ls "$B"/*.tar.zst | wc -l)" -ge 5
check "MANIFEST.csv on ORC" test -s "$C1/MANIFEST.csv"
check "no planted private string in any bundle" sh -c "for f in '$B'/*.tar.zst; do zstd -dc \"\$f\" | grep -a -q -e fakeorcuser -e fakenode1.rc.byu.edu && exit 1; done; exit 0"
check "no home path in any bundle" sh -c "for f in '$B'/*.tar.zst; do zstd -dc \"\$f\" | grep -a -q -e '/home/runner' -e '$FAKE/home' && exit 1; done; exit 0"
check "a Slurm log was scrubbed" grep -q ",yes," "$C1/MANIFEST.csv"
check "fetch: DATA.md" test -s "$MLIP_RESULTS/DATA.md"
check "fetch: small files in the results" test "$(find "$MLIP_RESULTS/files" -type f | wc -l)" -ge 20
check "fetch: no trajectory or restart in the results" test "$(find "$MLIP_RESULTS/files" -name '*.lammpstrj' -o -name 'restart.*' -o -name '*.extxyz' | wc -l)" -eq 0
check "fetch: every bundle encrypted into a slot" test "$(find "$FAKE/outbox" -name '*.tar.zst.age' | wc -l)" -eq "$(ls "$B"/*.tar.zst | wc -l)"
ok=1
for e in "$FAKE"/outbox/slot-*/*.tar.zst.age; do
    for k in test.key test2.key; do
        age -d -i "$FAKE/$k" "$e" | sha256sum | cut -c1-64 > "$FAKE/dec.sha"
        grep -q "$(cat "$FAKE/dec.sha")" "$B/bundles.csv" || ok=0
    done
done
check "fetch: each encrypted bundle decrypts with either key to the sha256 ORC recorded" test "$ok" -eq 1
check "fetch: each slot's MANIFEST.csv.age is the results' MANIFEST.csv" sh -c "for m in '$FAKE'/outbox/slot-*/MANIFEST.csv.age; do age -d -i '$FAKE/test.key' \"\$m\" | cmp -s - '$MLIP_RESULTS/MANIFEST.csv' || exit 1; done"
check "fetch: MANIFEST.csv rows carry the artifact slot" grep -q "orc-data-01" "$MLIP_RESULTS/MANIFEST.csv"
check "fetch: the plain bundles were deleted from the runner" test "$(find "$FAKE/runner-tmp" -name '*.tar.zst' | wc -l)" -eq 0
echo "== 4b. a second fetch brings nothing new"
(cd "$REPO_DIR" && HOME=/home/runner $OM fetch prod-test) > "$FAKE/fetch2.txt" 2>&1
check "second fetch: 0 bundles" grep -q "fetch prod-test: 0 bundle(s) brought back" "$FAKE/fetch2.txt"
echo "== 4c. the Box and OneDrive copies, through stand-in request pages"
if [ -x "${UPLOAD_PYTHON:-/tmp/mlenv/pw/bin/python}" ]; then
    export UPLOAD_PYTHON="${UPLOAD_PYTHON:-/tmp/mlenv/pw/bin/python}"
    rm -f "$FAKE/uploads.log" "$FAKE/port"
    python3 "$T/test_request_upload.py" serve "$FAKE/port" "$FAKE/uploads.log" &
    srv=$!
    for _ in $(seq 1 50); do [ -s "$FAKE/port" ] && break; python3 -c "import time; time.sleep(0.2)"; done
    port=$(cat "$FAKE/port")
    BOX_ORC_UPLOAD_LINK="http://127.0.0.1:$port/request?token=FAKE-BOX-TOKEN-77&box=1" \
    ONEDRIVE_ORC_UPLOAD_LINK="http://127.0.0.1:$port/request?token=FAKE-OD-TOKEN-88" PI_RIG_CDP=http://127.0.0.1:9 \
        bash -c "cd '$REPO_DIR' && HOME=/home/runner $OM fetch prod-test" > "$FAKE/fetch3.txt" 2>&1
    kill "$srv" 2> /dev/null
    nb=$(ls "$B"/*.tar.zst | wc -l)
    check "Box: every bundle uploaded once" test "$(grep -c '^box ' "$FAKE/uploads.log")" -eq "$nb"
    check "OneDrive: every bundle uploaded once" test "$(grep -c '^onedrive ' "$FAKE/uploads.log")" -eq "$nb"
    check "bundles.csv records both copies, plain" python3 -c "import csv,sys; r=list(csv.DictReader(open('$MLIP_RESULTS/bundles.csv'))); sys.exit(0 if all(b['box'].endswith(', plain') and b['onedrive'].endswith(', plain') for b in r) else 1)"
    check "Box and OneDrive got the plain bundles (their own sha256)" python3 -c "import csv,sys; s={b['sha256'] for b in csv.DictReader(open('$MLIP_RESULTS/bundles.csv'))}; u={l.split()[3] for l in open('$FAKE/uploads.log')}; sys.exit(0 if s <= u else 1)"
    check "MANIFEST.csv rows marked box and onedrive" python3 -c "import csv,sys; r=list(csv.DictReader(open('$MLIP_RESULTS/MANIFEST.csv'))); sys.exit(0 if all(x['box']=='yes' and x['onedrive']=='yes' for x in r if x['bundle']) else 1)"
    check "neither link printed by fetch" sh -c "! grep -q -e FAKE-BOX-TOKEN -e FAKE-OD-TOKEN -e '127.0.0.1:$port' '$FAKE/fetch3.txt'"
    check "artifact slots untouched (no second artifact copy)" test "$(find "$FAKE/outbox" -name '*.tar.zst.age' | wc -l)" -eq "$nb"
else
    echo "no Playwright Python (UPLOAD_PYTHON); 4c skipped" | tee -a "$REPORT"
fi
echo "== 4d. the runner's own scan stops a bundle with a home path"
check "a bundle with a home path: flagged, nothing placed in the repo" python3 "$T/check_runner_scan.py" "$FAKE"
{ echo "## 4. Pack and fetch"; echo; sed -n '/^# Data kept/,$p' "$MLIP_RESULTS/DATA.md" | sed 's/^# /### /'; echo; } >> "$REPORT"
echo
echo "checks failed: $fails"
echo "" >> "$REPORT"
echo "Checks failed: $fails" >> "$REPORT"
exit $((fails > 0))
