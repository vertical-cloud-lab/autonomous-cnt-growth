#!/bin/bash
# The fetch's copies under the upload rules of 2026-12-12 (CLAUDE.md on main, "Encryption rules for ORC bundles"),
# on the GitHub runner: a synthetic campaign (no Slurm, no ML environments), a fake `ssh orc` and `scp`, two test
# age keys standing in for the ORC-data key and the transcript key, and the stand-in Box and OneDrive pages
# (mock_request_page.html, served by test_request_upload.py serve).
#
#   bash simulation/mlip/orc/tests/test_fetch_copies.sh [FAKE_DIR (default /tmp/fakefetch)]
#
# 0. orc_mlip.sh upload-test: the test file to both stand-in pages (Box's terms box ticked), then deleted from the
#    runner; with no link set it says nothing was tested (exit 1).
# A. a first fetch with no links: dry-run bundles, each encrypted into an artifact slot to both keys (each key
#    alone decrypts it to the sha256 ORC recorded); each slot has MANIFEST.csv.age, a byte copy of the results'
#    MANIFEST.csv, and a slot decrypted with the ORC-data key alone passes the archive workflow's manifest check
#    (base name and sha256, as zenodo_dataset.py reads it; with ZENODO_DATASET_PY, that script's own check too).
#    orc_mlip.sh installs the pinned age when the runner has none.
# B. the state prod1's first session left (2026-12-12, before the new rules: artifact copies to the transcript key
#    alone, recorded without a key list; OneDrive copies encrypted; no Box copy): a fetch in a new run with both
#    links copies each earlier bundle from ORC again, sends Box the plain bundle (its own sha256, the terms box
#    ticked) and remakes the artifact copy to both keys, keeping the earlier copy's record; OneDrive is not sent
#    again; fetched_utc and files/ stay as they were.
# C. new finished runs on ORC, in the same run: only they are brought back, with plain Box and OneDrive copies,
#    and the slots' MANIFEST.csv.age is the updated MANIFEST.csv.
# D. Box failing (its page answers 500): Box is stopped after its first failure; OneDrive still gets every copy.
# E. Box back, in a later run, in two batches (orc_mlip.sh fetch passes --max-bundles 1 to pack.py): D's bundles
#    are copied again for Box only, with no new artifact copy.
# Every fetch: neither link printed, no planted private string in any bundle, no plain bundle left on the runner.
# Needs zstd, age-keygen (on PATH, or AGE_DIR: the directory of an age release) for the test keys, curl (the pinned
# age, when the runner has none), /usr/bin/chromium, and python3 -m venv (Playwright, when UPLOAD_PYTHON is not set).
# Prints PASS/FAIL per check; exit 1 if any check failed.
set -uo pipefail
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ORC="$(dirname "$T")"
REPO_DIR="$(git -C "$ORC" rev-parse --show-toplevel)"
FAKE="${1:-/tmp/fakefetch}"
case "$FAKE" in /tmp/?*) ;; *) echo "FAKE_DIR must be under /tmp"; exit 2 ;; esac
rm -rf "$FAKE"
CAMP=copies-test
W="$FAKE/home/cnt_hpc/mlip"
C="$W/campaigns/$CAMP"
FB="$W/fetch/$CAMP"
mkdir -p "$FAKE/bin" "$C/logs" "$FAKE/runner-tmp"
ln -s "$REPO_DIR" "$FAKE/home/autonomous-cnt-growth"

KEYGEN="$(command -v age-keygen || echo "${AGE_DIR:-/nonexistent}/age-keygen")"
[ -x "$KEYGEN" ] || { echo "needs age-keygen for the test keys (on PATH, or AGE_DIR=an age release directory)"; exit 2; }
"$KEYGEN" -o "$FAKE/orcdata.key" 2> /dev/null
"$KEYGEN" -o "$FAKE/transcript.key" 2> /dev/null
K1="$("$KEYGEN" -y "$FAKE/orcdata.key")"
K2="$("$KEYGEN" -y "$FAKE/transcript.key")"

# fake ssh and scp, as in run_fake_campaign.sh: ORC is a directory here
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

make_run() {  # DIR JOB SEED: a finished run directory as the job scripts leave it (about 115 kB)
    python3 - "$@" <<'EOF'
import json, random, sys
from pathlib import Path
d, job, seed = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
rng = random.Random(seed)
(d / ".prov").mkdir(parents=True)
(d / ".prov/segment-1.json").write_text(json.dumps({"start_utc": "2026-12-11T10:00:00Z",
                                                    "end_utc": "2026-12-11T11:00:00Z"}))
(d / "PROVENANCE.json").write_text(json.dumps({"job": job, "state": "finished", "seed": seed}, indent=1))
(d / "log.lammps").write_text("".join(f"step {i} pe {rng.uniform(-9, -8):.6f}\n" for i in range(800)))
(d / "thermo.csv").write_text("step,T_K\n" + "".join(f"{i},{1100 + rng.uniform(-5, 5):.2f}\n" for i in range(200)))
(d / "traj.lammpstrj").write_text("".join(f"{i} {rng.random():.6f} {rng.random():.6f} {rng.random():.6f}\n"
                                          for i in range(2500)))
(d / "restart.1000").write_bytes(rng.randbytes(20000))
EOF
}
# the campaign's own files, with the private strings a real Slurm log can carry (pack must scrub them)
printf 'job_id,name,dependency,commit,cmd\n1001,j1a,,0000000,sbatch j1a.sbatch\n' > "$C/jobs.csv"
cat > "$C/logs/j1a_1001_0.out" <<EOF
running on fakenode1.rc.byu.edu as fakeorcuser
cwd $FAKE/home/cnt_hpc/mlip/campaigns/$CAMP/j1/T1100_k5000_s101
models /home/fakeorcuser/cnt_hpc/mlip/models
EOF
make_run "$C/j1/T1100_k5000_s101" j1a 1
make_run "$C/j1/T1300_k5000_s101" j1a 2

fails=0
check() {  # NAME CONDITION...: PASS or FAIL
    local name="$1"
    shift
    if "$@" > "$FAKE/check.out" 2>&1; then
        echo "PASS $name"
    else
        echo "FAIL $name"
        sed 's/^/     /' "$FAKE/check.out" | tail -n 5
        fails=$((fails + 1))
    fi
}

had_age="$(command -v age || true)"
export PATH="$FAKE/bin:$PATH" RUNNER_TEMP="$FAKE/runner-temp"
export ORC_DATA_AGE_RECIPIENT="$K1" CLAUDE_TRANSCRIPT_AGE_RECIPIENT="$K2" ORC_ARTIFACTS=1 PACK_MAX_BYTES=150000
export MLIP_PRIVATE="fakeorcuser,fakenode1.rc.byu.edu" MLIP_RESULTS="$FAKE/results/$CAMP" ORC_FETCH_TMP="$FAKE/runner-tmp"
export UPLOAD_TIMEOUT_MIN=0.2 PI_RIG_CDP=http://127.0.0.1:9
# the fake ssh passes the environment through (a real one does not): the ORC side's paths, as orc_mlip.sh sees them
export REPO="$FAKE/home/autonomous-cnt-growth" MLIP_WORK="$W"
unset BOX_ORC_UPLOAD_LINK ONEDRIVE_ORC_UPLOAD_LINK GITHUB_RUN_ID
OM="bash $ORC/orc_mlip.sh"

python3 "$T/test_request_upload.py" serve "$FAKE/port" "$FAKE/uploads.log" &
srv=$!
trap 'kill $srv 2> /dev/null' EXIT
for _ in $(seq 1 50); do [ -s "$FAKE/port" ] && break; python3 -c "import time; time.sleep(0.2)"; done
port="$(cat "$FAKE/port")"
BOX="http://127.0.0.1:$port/request?token=FAKE-BOX-TOKEN-77&box=1"
OD="http://127.0.0.1:$port/request?token=FAKE-OD-TOKEN-88"

phase_log() {  # LABEL: this phase's uploads, from the server's log (which it opens per upload)
    if [ -f "$FAKE/uploads.log" ]; then mv "$FAKE/uploads.log" "$FAKE/uploads-$1.log"; else : > "$FAKE/uploads-$1.log"; fi
}
fetch() {  # LABEL RUN_ID [VAR=VALUE ...] [-- OPTS]: orc_mlip.sh fetch as Actions run RUN_ID (its own outbox)
    local label="$1" run="$2" vars=() opts=()
    shift 2
    while [ $# -gt 0 ] && [ "$1" != -- ]; do vars+=("$1"); shift; done
    [ "${1:-}" = -- ] && shift && opts=("$@")
    (cd "$REPO_DIR" && env GITHUB_RUN_ID="$run" ORC_OUTBOX="$FAKE/outbox-$run" "${vars[@]}" $OM fetch "$CAMP" "${opts[@]}") \
        > "$FAKE/fetch-$label.txt" 2>&1
    phase_log "$label"
    echo "   $(grep -E "^fetch $CAMP:" "$FAKE/fetch-$label.txt" | cut -c1-140)"
}
uploads() {  # LABEL SERVICE STATE: how many uploads of that kind the phase saw
    grep -c "^$2 $3 " "$FAKE/uploads-$1.log"
}
plain_uploads() {  # LABEL SERVICE BUNDLE...: each bundle reached the service exactly once, as the plain file
    python3 - "$MLIP_RESULTS/bundles.csv" "$FAKE/uploads-$1.log" "$@" <<'EOF'
import csv, sys
bundles, log, label, service, *names = sys.argv[1:]
sha = {r["bundle"]: r["sha256"] for r in csv.DictReader(open(bundles))}
seen = [ln.split() for ln in open(log) if ln.startswith(f"{service} ok ")]
bad = 0
for n in names:
    hits = [s for s in seen if s[2] == n]
    if len(hits) != 1 or hits[0][3] != sha[n]:
        print(f"{n}: {len(hits)} upload(s), sha256 {'matches' if hits and hits[0][3] == sha[n] else 'differs'}")
        bad += 1
    elif service == "box" and hits[0][4] != "terms=on":
        print(f"{n}: Box's terms box not ticked")
        bad += 1
sys.exit(1 if bad or not names else 0)
EOF
}
dec_check() {  # OUTBOX: every bundle in it decrypts with each key alone to the sha256 ORC recorded
    python3 - "$1" "$AGE" "$FAKE/orcdata.key" "$FAKE/transcript.key" "$MLIP_RESULTS/bundles.csv" <<'EOF'
import csv, hashlib, subprocess, sys
from pathlib import Path
outbox, age, k1, k2, bundles = sys.argv[1:]
want = {r["bundle"]: r["sha256"] for r in csv.DictReader(open(bundles))}
n = bad = 0
for e in sorted(Path(outbox).glob("slot-*/*.tar.zst.age")):
    n += 1
    for k in (k1, k2):
        r = subprocess.run([age, "-d", "-i", k, str(e)], capture_output=True)
        if r.returncode or hashlib.sha256(r.stdout).hexdigest() != want.get(e.name[:-4]):
            print(f"{e.name}: not decrypted by {Path(k).name} to the recorded sha256")
            bad += 1
print(f"{n} encrypted bundles")
sys.exit(1 if bad or not n else 0)
EOF
}
zen_check() {  # OUTBOX RUN [now]: each slot, decrypted with the ORC-data key alone (as orc-data.yml does), holds the
    # MANIFEST.csv whose sha256 artifacts.csv gives for that artifact (with now: also the results' current one),
    # and passes the archive workflow's manifest check
    python3 - "$1" "$2" "${3:-}" "$AGE" "$FAKE/orcdata.key" "$MLIP_RESULTS" "$FAKE/zen" "${ZENODO_DATASET_PY:-}" <<'EOF'
import csv, hashlib, io, os, shutil, subprocess, sys
from pathlib import Path, PurePosixPath
outbox, run, now, age, key, res, scratch, zpy = sys.argv[1:]
rec = {r["artifact"]: r["manifest_sha256"] for r in csv.DictReader(open(Path(res) / "artifacts.csv")) if r["run"] == run}
current = hashlib.sha256((Path(res) / "MANIFEST.csv").read_bytes()).hexdigest()
bad = 0
slots = sorted(Path(outbox).glob("slot-*"))
for s in slots:
    d = Path(scratch) / f"{run}-{s.name}"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for e in sorted(s.glob("*.age")):
        subprocess.run([age, "-d", "-i", key, "-o", str(d / e.name[:-4]), str(e)], check=True)
    man = d / "MANIFEST.csv"
    got = hashlib.sha256(man.read_bytes()).hexdigest() if man.exists() else "none"
    want = rec.get(f"orc-data-{s.name.split('-')[1]}")
    if got != want or (now and got != current):
        print(f"{s.name}: MANIFEST.csv inside {got[:12]}, artifacts.csv says {str(want)[:12]}, results {current[:12]}")
        bad += 1
        continue
    listed = {}   # zenodo_dataset.py read_manifest: {base name: {sha256}} from the path and sha256 columns
    for r in csv.DictReader(io.StringIO(man.read_text(encoding="utf-8-sig"))):
        name = PurePosixPath((r.get("path") or "").replace("\\", "/")).name
        if name and (r.get("sha256") or "").strip():
            listed.setdefault(name, set()).add(r["sha256"].strip().lower())
    for f in sorted(d.iterdir()):
        if f.name != "MANIFEST.csv" and hashlib.sha256(f.read_bytes()).hexdigest() not in listed.get(f.name, ()):
            print(f"{s.name}/{f.name}: not in MANIFEST.csv with its sha256")
            bad += 1
    if zpy:   # the lab's own check, unchanged
        r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); "
                            "import zenodo_dataset as z; z.check_data()", str(Path(zpy).parent)],
                           env=dict(os.environ, DATA_DIR=str(d)), capture_output=True, text=True)
        print(f"{s.name}: zenodo_dataset.py check_data: {(r.stdout + r.stderr).strip()[-160:]}")
        bad += r.returncode != 0
print(f"{len(slots)} slot(s)")
sys.exit(1 if bad or not slots else 0)
EOF
}
rows_ok() {  # CSV EXPR: the Python expression EXPR holds for every row r of CSV (re is imported), and there are rows
    python3 -c "
import csv, re, sys
rows = list(csv.DictReader(open(sys.argv[1])))
bad = [r.get('bundle') or r.get('path') or r.get('run') for r in rows if not ($2)]
print(len(rows), 'rows; failing:', bad[:4])
sys.exit(1 if bad or not rows else 0)" "$1"
}
private_free() {  # no planted private string in any bundle (the username, a full hostname, a home path)
    for f in "$FB"/*.tar.zst; do
        zstd -dc "$f" | grep -a -q -e fakeorcuser -e byu.edu -e /home/ -e "$FAKE/home" && { echo "$f"; return 1; }
    done
    return 0
}

echo "== 0. orc_mlip.sh upload-test (stand-in Box and OneDrive pages)"
(cd "$REPO_DIR" && env BOX_ORC_UPLOAD_LINK="$BOX" ONEDRIVE_ORC_UPLOAD_LINK="$OD" $OM upload-test) > "$FAKE/upload-test.txt" 2>&1
rc=$?
phase_log 0
sed 's/^/   /' "$FAKE/upload-test.txt" | grep -E "upload of|installing|not set" || true
check "upload-test: exit 0, both pages confirmed" test "$rc" -eq 0
check "upload-test: Box got the test file, with the terms box ticked" \
    grep -qE '^box ok ORC_upload-test_[0-9]{8}T[0-9]{6}Z\.txt [0-9a-f]{64} terms=on news=off$' "$FAKE/uploads-0.log"
check "upload-test: OneDrive got the test file, with nothing ticked" \
    grep -qE '^onedrive ok ORC_upload-test_[0-9]{8}T[0-9]{6}Z\.txt [0-9a-f]{64} terms=off news=off$' "$FAKE/uploads-0.log"
check "upload-test: the test file is deleted from the runner" test -z "$(find "$RUNNER_TEMP" -name 'ORC_upload-test_*')"
(cd "$REPO_DIR" && $OM upload-test) > "$FAKE/upload-test-none.txt" 2>&1
rc=$?
check "upload-test with no link set: exit 1, nothing was tested" \
    sh -c "[ $rc -eq 1 ] && grep -q 'nothing was tested' '$FAKE/upload-test-none.txt'"

echo "== A. first fetch, no links: dry-run bundles, artifact copies to both keys"
fetch A 1001
nA=$(ls "$FB"/*.tar.zst | wc -l)
if [ -z "$had_age" ]; then
    check "A: orc_mlip.sh installed the pinned age (checksum-verified)" \
        grep -q "installed age 1.3.2 (checksum-verified)" "$FAKE/fetch-A.txt"
fi
AGE="$(command -v age || echo "$RUNNER_TEMP/orc-tools/age/age")"
check "A: $nA bundles made and brought back" grep -q "^fetch $CAMP: $nA bundle(s) brought back and checked, 0 copied again" "$FAKE/fetch-A.txt"
check "A: at least 3 bundles (the campaign's files, and j1a split in two)" test "$nA" -ge 3
check "A: the fetch names both keys" grep -q "^artifact copies: encrypted to the key age1.* and key age1" "$FAKE/fetch-A.txt"
check "A: every bundle has an artifact copy" test "$(find "$FAKE/outbox-1001" -name '*.tar.zst.age' | wc -l)" -eq "$nA"
check "A: each copy decrypts with either key alone to ORC's sha256" dec_check "$FAKE/outbox-1001"
check "A: each slot's MANIFEST.csv.age is the results' MANIFEST.csv (artifacts.csv has its sha256), and the decrypted slot passes the manifest check" \
    zen_check "$FAKE/outbox-1001" 1001 now
check "A: MANIFEST.csv has a row per bundle with its plain sha256" python3 -c "
import csv, sys
b = {r['bundle']: r['sha256'] for r in csv.DictReader(open('$MLIP_RESULTS/bundles.csv'))}
m = {r['path']: r['sha256'] for r in csv.DictReader(open('$MLIP_RESULTS/MANIFEST.csv')) if r['state'] == 'bundle'}
sys.exit(0 if b == m else 1)"
check "A: bundles.csv records both keys for every copy" rows_ok "$MLIP_RESULTS/bundles.csv" "r['age_recipients'] == '$K1 $K2'"
check "A: DATA.md gives MANIFEST.csv's sha256" grep -q "MANIFEST.csv\` sha256: \`$(sha256sum "$MLIP_RESULTS/MANIFEST.csv" | cut -c1-64)\`" "$MLIP_RESULTS/DATA.md"
check "A: small files in the repo, no trajectory or restart" sh -c "[ \$(find '$MLIP_RESULTS/files' -type f | wc -l) -ge 4 ] && [ -z \"\$(find '$MLIP_RESULTS/files' -name '*.lammpstrj' -o -name 'restart.*')\" ]"
check "A: no planted private string in any bundle" private_free

echo "== B. prod1's state (copies made before 2026-12-12); a new run with both links"
cp "$MLIP_RESULTS/bundles.csv" "$FAKE/bundles-A.csv"
(cd "$MLIP_RESULTS/files" && find . -type f -exec sha256sum {} + | sort) > "$FAKE/files-A.sha"
python3 - "$MLIP_RESULTS" <<'EOF'
# as prod1 was left: copies to the transcript key alone (no key list recorded), OneDrive copies encrypted, no Box
import csv, sys
from pathlib import Path
res = Path(sys.argv[1])
rows = list(csv.DictReader(open(res / "bundles.csv")))
for r in rows:
    r.update(age_recipients="", box="", onedrive=f"uploaded 2026-12-11T20:00:00Z, {r['age_file']} sha256 {r['age_sha256']}")
with open(res / "bundles.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
cols = csv.DictReader(open(res / "MANIFEST.csv")).fieldnames
man = [r for r in csv.DictReader(open(res / "MANIFEST.csv")) if r["state"] != "bundle"]
for r in man:
    r.update(box="", onedrive="yes" if r["bundle"] else "")
with open(res / "MANIFEST.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, cols)
    w.writeheader()
    w.writerows(man)
EOF
fetch B 1002 BOX_ORC_UPLOAD_LINK="$BOX" ONEDRIVE_ORC_UPLOAD_LINK="$OD"
earlier=$(cut -d, -f1 "$MLIP_RESULTS/bundles.csv" | tail -n +2)
check "B: each earlier bundle copied again, nothing new" grep -q "^fetch $CAMP: 0 bundle(s) brought back and checked, $nA copied again" "$FAKE/fetch-B.txt"
check "B: Box got each earlier bundle once, plain (its own sha256), terms box ticked" plain_uploads B box $earlier
check "B: OneDrive not sent again" test "$(uploads B onedrive ok)" -eq 0
check "B: artifact copies remade to both keys, in this run's artifact" sh -c "[ \$(find '$FAKE/outbox-1002' -name '*.tar.zst.age' | wc -l) -eq $nA ]"
check "B: bundles.csv: both keys, this run's artifact" rows_ok "$MLIP_RESULTS/bundles.csv" "r['age_recipients'] == '$K1 $K2' and r['artifact'].startswith('run 1002, orc-data-')"
check "B: each earlier copy's record kept (run 1001, transcript key)" rows_ok "$MLIP_RESULTS/bundles.csv" "re.fullmatch(r'run 1001, orc-data-01, \S+\.age to the transcript key, age sha256 [0-9a-f]{64}', r['artifact_earlier'])"
check "B: each remade copy decrypts with either key alone" dec_check "$FAKE/outbox-1002"
check "B: the slots pass the manifest check" zen_check "$FAKE/outbox-1002" 1002 now
check "B: Box cells say plain; OneDrive's earlier cells unchanged" rows_ok "$MLIP_RESULTS/bundles.csv" "re.fullmatch(r'uploaded \S+, plain', r['box']) and r['onedrive'].startswith('uploaded 2026-12-11T20:00:00Z, ')"
check "B: fetched_utc unchanged" python3 -c "
import csv, sys
a, b = ([(r['bundle'], r['fetched_utc']) for r in csv.DictReader(open(f))] for f in sys.argv[1:])
sys.exit(0 if a == b and all(t for _, t in a) else 1)" "$FAKE/bundles-A.csv" "$MLIP_RESULTS/bundles.csv"
check "B: files/ unchanged" sh -c "cd '$MLIP_RESULTS/files' && find . -type f -exec sha256sum {} + | sort | cmp -s - '$FAKE/files-A.sha'"
check "B: MANIFEST.csv marks every packed file box yes" python3 -c "
import csv, sys
r = [x for x in csv.DictReader(open('$MLIP_RESULTS/MANIFEST.csv')) if x['bundle']]
sys.exit(0 if r and all(x['box'] == 'yes' and x['onedrive'] == 'yes' for x in r) else 1)"

echo "== C. new finished runs on ORC, same run"
make_run "$C/j1/T1100_k5000_s102" j1b 3
printf '1003,j1b,afterok:1002,0000000,sbatch j1b.sbatch\n' >> "$C/jobs.csv"
cut -d, -f1 "$MLIP_RESULTS/bundles.csv" | tail -n +2 | sort > "$FAKE/before-C.txt"
fetch C 1002 BOX_ORC_UPLOAD_LINK="$BOX" ONEDRIVE_ORC_UPLOAD_LINK="$OD"
newC=$(cut -d, -f1 "$MLIP_RESULTS/bundles.csv" | tail -n +2 | sort | comm -13 "$FAKE/before-C.txt" -)
newC=$(echo $newC)
nC=$(echo $newC | wc -w)
check "C: only the new bundles brought back ($nC: j1b and the changed jobs.csv)" sh -c "[ $nC -ge 2 ] && grep -q '^fetch $CAMP: $nC bundle(s) brought back and checked, 0 copied again' '$FAKE/fetch-C.txt'"
check "C: Box got each new bundle once, plain, terms box ticked" plain_uploads C box $newC
check "C: OneDrive got each new bundle once, plain" plain_uploads C onedrive $newC
check "C: nothing else uploaded" test "$(wc -l < "$FAKE/uploads-C.log")" -eq $((2 * nC))
check "C: every copy in the run's slots decrypts with either key" dec_check "$FAKE/outbox-1002"
check "C: the slots' MANIFEST.csv.age is the updated MANIFEST.csv, and passes the check" zen_check "$FAKE/outbox-1002" 1002 now

echo "== D. Box failing (its page answers 500)"
make_run "$C/j2/run1" j2 4
make_run "$C/j2/run2" j2 5
cut -d, -f1 "$MLIP_RESULTS/bundles.csv" | tail -n +2 | sort > "$FAKE/before-D.txt"
fetch D 1003 BOX_ORC_UPLOAD_LINK="$BOX&fail=1" ONEDRIVE_ORC_UPLOAD_LINK="$OD"
newD=$(cut -d, -f1 "$MLIP_RESULTS/bundles.csv" | tail -n +2 | sort | comm -13 "$FAKE/before-D.txt" -)
newD=$(echo $newD)
nD=$(echo $newD | wc -w)
check "D: Box tried once, then stopped for this fetch" sh -c "[ \$(grep -c '^box ' '$FAKE/uploads-D.log') -eq 1 ] && grep -q '^box: stopped after a failed upload' '$FAKE/fetch-D.txt'"
check "D: the failure is reported, with the form's controls" grep -q "box upload of .*failed at 'wait for the confirmation'" "$FAKE/fetch-D.txt"
check "D: OneDrive got each new bundle once, plain" plain_uploads D onedrive $newD
check "D: the new bundles have no Box copy recorded, and their OneDrive copy is plain" rows_ok "$MLIP_RESULTS/bundles.csv" "r['bundle'] not in '$newD'.split() or (not r['box'] and r['onedrive'].endswith(', plain'))"

echo "== E. Box back, in a later run, one bundle per fetch"
fetch E1 1004 BOX_ORC_UPLOAD_LINK="$BOX" ONEDRIVE_ORC_UPLOAD_LINK="$OD" -- --max-bundles 1
check "E: --max-bundles 1 reaches pack.py: one copied again, the other left for later" \
    grep -q "^fetch $CAMP: 0 bundle(s) brought back and checked, 1 copied again for missing copies, $((nD - 1)) left on ORC" "$FAKE/fetch-E1.txt"
fetch E 1004 BOX_ORC_UPLOAD_LINK="$BOX" ONEDRIVE_ORC_UPLOAD_LINK="$OD"
cat "$FAKE/uploads-E1.log" >> "$FAKE/uploads-E.log"
check "E: D's bundles copied again for Box only" sh -c "grep -q '^fetch $CAMP: 0 bundle(s) brought back and checked, $((nD - 1)) copied again' '$FAKE/fetch-E.txt' && [ $(uploads E onedrive ok) -eq 0 ]"
check "E: Box got each of D's bundles once, plain" plain_uploads E box $newD
check "E: no new artifact copy (D's copies already have both keys)" test "$(find "$FAKE/outbox-1004" -name '*.age' 2> /dev/null | wc -l)" -eq 0
check "E: every bundle now has all three copies" rows_ok "$MLIP_RESULTS/bundles.csv" "r['artifact'] and r['box'] and r['onedrive']"
check "artifacts.csv: one row per artifact filled (runs 1001, 1002, 1003), each with the MANIFEST.csv inside it" \
    sh -c "[ \"\$(cut -d, -f1 '$MLIP_RESULTS/artifacts.csv' | tail -n +2 | sort -u | tr '\n' ' ')\" = '1001 1002 1003 ' ]"
for run in 1001 1002 1003; do
    check "  run $run's artifact holds the MANIFEST.csv artifacts.csv names" zen_check "$FAKE/outbox-$run" "$run"
done
check "DATA.md lists the three artifacts with their manifest sha256" rows_ok "$MLIP_RESULTS/artifacts.csv" "r['manifest_sha256'] in open('$MLIP_RESULTS/DATA.md').read()"

echo "== every fetch"
check "neither link printed" sh -c "! grep -l -e FAKE-BOX-TOKEN -e FAKE-OD-TOKEN -e '127.0.0.1:$port' '$FAKE'/fetch-*.txt '$FAKE'/upload-test*.txt"
check "no planted private string in any bundle" private_free
check "no plain bundle left on the runner" test "$(find "$FAKE/runner-tmp" -name '*.tar.zst' | wc -l)" -eq 0
sed -n '/^# Data kept/,$p' "$MLIP_RESULTS/DATA.md" > "$FAKE/DATA.md"
echo
echo "checks failed: $fails"
exit $((fails > 0))
