"""Helpers for twin/orc/orc.sh (the CNT twin on BYU's supercomputer). Standard library only, Python 3.9 or newer (a
login node's own python3), so the plan, status, provenance and pack steps need no environment. Ported from byu-vcl's
``hpc/byu_rc/twin_orc.py`` (its main branch).

    python3 twin_orc.py name PLAN              # a plan's name: its "name", else the file's stem
    python3 twin_orc.py tree PLAN              # the code tree the plan was made for ("code_tree")
    python3 twin_orc.py jobs PLAN              # the plan's job numbers
    python3 twin_orc.py todo DIR [--exclude 3,7]   # Slurm --array list of the jobs with runs left, each counted in
                                               # its own worktree (DIR/jobs/job-<k>), less the jobs given (queued)
    python3 twin_orc.py status DIR             # per job: runs, rows, the last GP check's verdict, what is staged
    python3 twin_orc.py provenance OUT START_EPOCH CMD... # PROVENANCE.json for one array task (CLAUDE.md, ORC
                                               # provenance, point 2), from the Slurm environment and the job's files
    python3 twin_orc.py manifest DIR           # MANIFEST.csv of the plan's campaign: every staged file, its size,
                                               # sha256 and where each copy lives
    python3 twin_orc.py scrub DIR              # home paths, the username, /run/user/<uid>, the numeric user id and
                                               # BYU host names out of every text file under DIR; rows are only
                                               # checked, and any mention stops the pack
    python3 twin_orc.py hours SLURM_TIME       # a Slurm --time -> twin.bench --hours (the limit less 45 minutes)
    python3 twin_orc.py seconds SLURM_TIME     # a Slurm --time (or squeue's %L) in seconds

    Chained plans (rows that checkpoint and carry on in the next job; twin/checkpoint.py, orc.sh's CHAIN):
    python3 twin_orc.py ckpt-progress DIR JOB  # JSON: each of the job's runs -> checkpoint calls, day, done
    python3 twin_orc.py chain-gate DIR JOB     # at a job's start: "go", or "end: <why>" (its chain ended, rows done)
    python3 twin_orc.py chain DIR JOB START_EPOCH RC BEFORE_JSON
                                               # at a job's end: list every checkpoint its rows kept (CHECKPOINTS.csv,
                                               # sha256), add the job to the chain's ledger (chain/job-<k>.csv, its
                                               # core-hours) and print "continue", "done" or "stop"
    python3 twin_orc.py chain-status DIR       # per job: jobs so far, core-hours across the chain, each row's day

DIR is a plan's directory, ``$RUN_DIR/twin/<plan>`` (``RUN_DIR`` is the session's folder, ``~/cnt_hpc/runs/<thread>-<run
id>``): the plan's file, ``commit``, ``jobs/job-<k>/`` (one git worktree a job, at ``commit``) and
``stage/rows-<plan>-<k>/`` (each job's rows, GP check, manifest and PROVENANCE.json, laid out as twin-slices.yml's
``rows-<plan>-<k>`` artifact, so ``twin/ci/twin_slices.py fold`` takes them unchanged).
"""
from __future__ import annotations

import csv
import getpass
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def load(path) -> dict:
    return json.loads(Path(path).read_text())


def name_of(path) -> str:
    return load(path).get("name") or Path(path).stem


def plan_in(d: Path) -> Path:
    files = [Path(p) for p in glob.glob(str(d / "*.json"))]
    if len(files) != 1:
        raise SystemExit(f"expected one plan file in {d.name}, found {len(files)}")
    return files[0]


def array_spec(ids) -> str:
    """1,2,3,5,7,8 -> 1-3,5,7-8"""
    spans = []
    for i in sorted(ids):
        if spans and i == spans[-1][1] + 1:
            spans[-1][1] = i
        else:
            spans.append([i, i])
    return ",".join(f"{a}-{b}" if b > a else f"{a}" for a, b in spans)


def done_ids(runs_dir: Path) -> set:
    out = set()
    if not runs_dir.exists():
        return out
    for p in sorted(runs_dir.glob("*.jsonl")):
        if p.name.endswith(".errors.jsonl"):
            continue
        for line in p.read_text().splitlines():
            if line.strip():
                try:
                    out.add(json.loads(line).get("run_id"))
                except json.JSONDecodeError:
                    pass
    return out


def runs_dir(d: Path, job) -> Path:
    return d / "jobs" / f"job-{job}" / "twin" / "out" / "bench" / "runs"


def left_by_job(d: Path) -> dict:
    plan = load(plan_in(d))
    out = {}
    for j in plan["jobs"]:
        done = done_ids(runs_dir(d, j["job"]))
        out[int(j["job"])] = [r for r in j["runs"] if r not in done]
    return out


def only_jobs() -> set:
    """JOBS (e.g. "30" or "0-3,12"): only those plan jobs, as a smoke job before the rest (issue 72, 2026-12-29)."""
    out = set()
    for x in re.split(r"[ ,]+", os.environ.get("JOBS", "")):
        if x.strip():
            a, _, b = x.partition("-")
            out |= set(range(int(a), int(b or a) + 1))
    return out


def wanted(j: dict) -> bool:
    """A plan job TIERS and JOBS leave in (both unset: every job)."""
    tiers = {x.strip() for x in re.split(r"[ ,]+", os.environ.get("TIERS", "")) if x.strip()}
    jobs = only_jobs()
    return (not tiers or str(j.get("tier", "")) in tiers) and (not jobs or int(j["job"]) in jobs)


def cmd_todo(d: Path, exclude: str):
    skip = {int(x) for x in re.split(r"[ ,]+", exclude or "") if x.strip()}
    # TIERS (e.g. "1,2"): only the plan jobs of those tiers, for a plan whose jobs carry one (issue 72, 2026-12-25);
    # JOBS: only those plan jobs (issue 72, 2026-12-29)
    skip |= {int(j["job"]) for j in load(plan_in(d))["jobs"] if not wanted(j)}
    todo = [k for k, rs in left_by_job(d).items() if rs and k not in skip]
    if todo:
        print(array_spec(todo))


def gp_verdict(p: Path) -> str:
    if not p.exists():
        return "-"
    try:
        d = load(p)
    except Exception:
        return "unreadable"
    c = d.get("comparison") or {}
    cpu = (d.get("env") or {}).get("cpu") or "?"
    if c.get("match"):
        return f"match ({cpu})"
    bad = sorted(k for k, v in (c.get("probe") or {}).items() if v is not True)
    runs = sorted(k for k, v in (c.get("runs") or {}).items() if v is not True)
    return f"differs: {', '.join(bad + runs) or '?'} ({cpu})"


def cmd_status(d: Path):
    plan = load(plan_in(d))
    name = plan.get("name") or plan_in(d).stem
    left = left_by_job(d)
    print(f"plan {name}: commit {(d / 'commit').read_text().strip()[:7]}, {plan.get('n_runs')} runs in "
          f"{len(plan['jobs'])} jobs, about {plan.get('est_core_h')} core-hours (everything is simulated)")
    print("| Job | Runs | Rows | Last GP check | Staged |")
    print("|---|---|---|---|---|")
    n_rows = 0
    for j in plan["jobs"]:
        k = int(j["job"])
        wt = d / "jobs" / f"job-{k}"
        rows = len(j["runs"]) - len(left[k])
        n_rows += rows
        m = d / "stage" / f"rows-{name}-{k}" / "slices" / name / f"job-{k}" / "manifest.json"
        staged = "-"
        if m.exists():
            mm = load(m)
            staged = f"{mm.get('n_rows')} new, {mm.get('n_waiting')} waiting"
        gp = gp_verdict(wt / "twin" / "out" / "bench" / "slices" / name / f"job-{k}" / "gpcheck.json")
        print(f"| {k} | {len(j['runs'])} | {rows} | {gp} | {staged} |")
    print(f"\n{n_rows} of {sum(len(j['runs']) for j in plan['jobs'])} runs have rows on ORC; "
          f"jobs with runs left: {array_spec([k for k, rs in left.items() if rs]) or 'none'}")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _run(*cmd) -> str:
    try:
        return subprocess.run(list(cmd), capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return ""


def cmd_provenance(out: Path, start: str, cmd: list):
    """PROVENANCE.json for one array task, written into its job folder (and so staged with its rows): the job id,
    partition and node type, start and end UTC, the commit, the command line, the environment lock and its hash, and
    every input and output with its size and sha256. Paths are relative to the worktree; no host name, no user."""
    wt = Path.cwd().resolve()
    out = out.resolve()
    jd = out.parent
    lock = jd / "env-lock.txt"
    freeze = _run(sys.executable, "-m", "pip", "freeze", "--all")
    conda = _run("conda", "list", "--explicit")
    mods = _run("bash", "-lc", "module -t list 2>&1")
    lock.write_text("# pip freeze --all\n" + freeze + "\n# conda list --explicit\n" + conda
                    + "\n# module -t list\n" + mods)
    cpu = ""
    try:
        cpu = next(l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name"))
    except Exception:
        pass
    inputs = []
    for rel in ["twin/requirements.txt", "simulation/campaign/out/truth_max.json", "twin/out/checks/gpcheck.json",
                os.environ.get("PLAN_FILE_REL", "")]:
        p = wt / rel
        if rel and p.is_file():
            inputs.append(dict(path=rel, bytes=p.stat().st_size, sha256=sha256(p)))
    sb = os.environ.get("ORC_SBATCH")
    if sb and Path(sb).is_file():
        inputs.append(dict(path="twin/orc/" + Path(sb).name, bytes=Path(sb).stat().st_size, sha256=sha256(Path(sb))))
    outputs = []
    for p in sorted(jd.rglob("*")):
        if p.is_file() and p.name != "PROVENANCE.json":
            outputs.append(dict(path=str(p.relative_to(wt)), bytes=p.stat().st_size, sha256=sha256(p)))
    for p in sorted((wt / "twin" / "out" / "bench" / "runs").glob(f"*.slice-{os.environ.get('SLICE', '')}*.jsonl")):
        outputs.append(dict(path=str(p.relative_to(wt)), bytes=p.stat().st_size, sha256=sha256(p)))
    dropped = "nothing: rows are complete records (no checkpoints, no intermediate files)"
    ck = os.environ.get("TWIN_CKPT_DIR")
    if ck and Path(ck).is_dir():
        # a chained job: the checkpoint each row resumed from is an input, every checkpoint it wrote an output (paths
        # relative to the plan's folder, where the rows' checkpoints live: ckpt/<run id>/keep/call<N>.bin)
        pd = Path(ck).resolve().parent
        before = {}
        if os.environ.get("CKPT_BEFORE") and Path(os.environ["CKPT_BEFORE"]).is_file():
            before = load(os.environ["CKPT_BEFORE"])
        job = os.environ.get("SLURM_JOB_ID")
        for r, pr in sorted(before.items()):
            f = Path(ck) / r / "keep" / f"call{int(pr.get('n_calls') or 0):07d}.bin"
            if not pr.get("done") and int(pr.get("n_calls") or 0) > 0 and f.is_file():
                inputs.append(dict(path="<plan>/" + str(f.resolve().relative_to(pd)), bytes=f.stat().st_size,
                                   sha256=sha256(f), role="the checkpoint this job resumed"))
        for f in sorted(Path(ck).glob("*/keep/call*.bin")) + sorted(Path(ck).glob("*/DONE.json")):
            h = ckpt_header(f) if f.suffix == ".bin" else None
            if (h is not None and str(h.get("job")) == str(job)) or (f.name == "DONE.json" and str(
                    load(f).get("job") or job) == str(job) and f.stat().st_mtime >= int(start)):
                outputs.append(dict(path="<plan>/" + str(f.resolve().relative_to(pd)), bytes=f.stat().st_size,
                                    sha256=sha256(f)))
        dropped = ("nothing: every checkpoint the rows wrote is kept (<plan>/ckpt/<run id>/keep/, listed with its "
                   "sha256 in <plan>/CHECKPOINTS.csv, bundled by orc.sh pack-ckpt)")
    commit = _run("git", "rev-parse", "HEAD").strip()
    prov = dict(
        job_id=os.environ.get("SLURM_ARRAY_JOB_ID") or os.environ.get("SLURM_JOB_ID"),
        array_task=os.environ.get("SLURM_ARRAY_TASK_ID"), restart=os.environ.get("SLURM_RESTART_COUNT"),
        partition=os.environ.get("SLURM_JOB_PARTITION"), qos=os.environ.get("SLURM_JOB_QOS"),
        node_type=dict(cpu=cpu, cpus=os.environ.get("SLURM_CPUS_PER_TASK"),
                       constraint=os.environ.get("CONSTRAINT") or None),
        start_utc=datetime.fromtimestamp(int(start), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        end_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        commit=commit, command=" ".join(cmd), pin=os.environ.get("TWIN_PIN"),
        env_lock=dict(path=str(lock.relative_to(wt)), sha256=sha256(lock)),
        seeds="every row records its seeds (row['seeds'], row['cfg']['seed']); see twin/seeding.py",
        inputs=inputs, outputs=outputs,
        dropped=dropped,
    )
    out.write_text(json.dumps(prov, indent=1) + "\n")
    print(f"PROVENANCE.json: {len(inputs)} inputs, {len(outputs)} outputs")


def cmd_manifest(d: Path):
    """MANIFEST.csv for the plan's campaign: every staged file with its size and sha256, and where copies live."""
    name = load(plan_in(d)).get("name") or plan_in(d).stem
    st = d / "stage"
    rows = []
    for p in sorted(st.rglob("*")) if st.exists() else []:
        if p.is_file():
            rows.append(dict(file=str(p.relative_to(st)), bytes=p.stat().st_size, sha256=sha256(p),
                             copies="ORC $RUN_DIR/twin/" + name + "/stage (working space, not an archive); "
                                    "repo twin/out/bench after fetch"))
    with open(d / "MANIFEST.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "bytes", "sha256", "copies"])
        w.writeheader()
        w.writerows(rows)
    shutil_copy(d / "MANIFEST.csv", st / "MANIFEST.csv")
    print(f"MANIFEST.csv: {len(rows)} files, {sum(r['bytes'] for r in rows) / 1e6:.2f} MB")


def shutil_copy(a: Path, b: Path):
    b.parent.mkdir(parents=True, exist_ok=True)
    b.write_bytes(a.read_bytes())


BYU_HOST = re.compile(r"\b[a-z0-9][a-z0-9-]*(\.[a-z0-9-]+)*\.byu\.edu\b", re.I)


def cmd_scrub(d: Path) -> int:
    home = os.environ.get("HOME", "")
    homes = sorted({h for h in (home, os.path.realpath(home)) if h and h != "/"}, key=len, reverse=True)
    user = os.environ.get("USER") or getpass.getuser()
    word = re.compile(r"\b" + re.escape(user) + r"\b") if user else None
    uid_word = re.compile(r"\b%d\b" % os.getuid())

    def mentions(text: str) -> bool:
        return any(h in text for h in homes) or bool(word and word.search(text)) or bool(BYU_HOST.search(text))

    changed = checked = 0
    bad = []
    for p in sorted(x for x in d.rglob("*") if x.is_file()):
        rel = p.relative_to(d)
        is_row = p.parent.name == "runs" and p.name.endswith(".jsonl")
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, ValueError):
            continue
        if is_row:
            checked += 1
            if mentions(text):
                bad.append(str(rel))
            continue
        new = text
        for h in homes:
            new = new.replace(h, "~")
        if word:
            new = word.sub("<user>", new)
        new = re.sub(r"/run/user/\d+", "/run/user/<uid>", new)
        new = BYU_HOST.sub("<host>", new)
        if p.suffix not in (".json", ".jsonl", ".csv", ".txt"):     # logs: the numeric user id anywhere
            new = uid_word.sub("<uid>", new)
        if new != text:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"scrub: {changed} text files had home paths, the username, the user id or host names replaced; "
          f"{checked} row files checked, {len(bad)} with a mention")
    if bad:
        print("these row files mention the home directory, the username or a host, so nothing is packed: "
              + ", ".join(bad[:10]))
        return 1
    return 0


def slurm_seconds(t: str) -> int:
    """A Slurm time ([days-]hours:minutes:seconds, minutes, minutes:seconds, or squeue's %L) in seconds. ValueError
    for UNLIMITED, NOT_SET, INVALID or an empty string."""
    t = t.strip()
    if not t or not t[0].isdigit():
        raise ValueError(f"not a Slurm time: {t!r}")
    if "-" in t:
        dd, rest = t.split("-", 1)
        p = [int(x) for x in rest.split(":")] + [0, 0]
        return int(dd) * 86400 + p[0] * 3600 + p[1] * 60 + p[2]
    p = [int(x) for x in t.split(":")]
    return p[0] * 60 if len(p) == 1 else p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]


def cmd_hours(t: str):
    print(f"{max(0.25, slurm_seconds(t) / 3600 - 0.75):.2f}")


# ------------------------------------------------------------------------------------------------ chained plans
# A chained plan's rows checkpoint into DIR/ckpt/<run id>/ (twin/checkpoint.py: ckpt.bin, ckpt.prev.bin, DONE.json).
# Each job of a chain resumes them; at its end, ``chain`` keeps every row's newest checkpoint under DIR/ckpt-keep/
# (a hard link, or a copy where links fail: the rolling file is replaced, the kept one is not), lists it with its
# sha256 in DIR/CHECKPOINTS.csv (CLAUDE.md's ORC provenance rules: restart and checkpoint files are kept), adds the
# job to DIR/chain/job-<k>.csv and decides whether the plan job goes on.
CKPT_MAGIC = b"TWINCKPT1\n"
LEDGER = ["slurm_job", "array_task", "restart", "start_utc", "end_utc", "elapsed_s", "cpus", "core_h", "rc",
          "rows", "rows_done", "calls_before", "calls_after", "max_day", "verdict"]


def ckpt_header(p: Path):
    try:
        with open(p, "rb") as fh:
            if fh.read(len(CKPT_MAGIC)) != CKPT_MAGIC:
                return None
            return json.loads(fh.readline())
    except (OSError, ValueError):
        return None


def row_progress(d: Path) -> dict:
    """One row folder: the newest readable checkpoint's call count and day, or done."""
    if (d / "DONE.json").exists():
        try:
            out = load(d / "DONE.json")
        except Exception:
            out = {}
        return dict(n_calls=out.get("n_calls"), day=None, done=True, file="DONE.json")
    best = None
    for f in [d / "ckpt.bin", d / "ckpt.prev.bin"] + sorted(d.glob(".ckpt.*.tmp")):
        h = ckpt_header(f) if f.exists() else None
        if h and (best is None or int(h.get("n_calls", -1)) > best[0]):
            best = (int(h.get("n_calls", -1)), f, h)
    if best is None:
        return dict(n_calls=0, day=None, done=False, file=None)
    return dict(n_calls=best[0], day=best[2].get("day"), done=False, file=best[1].name,
                cum_cpu_s=best[2].get("cum_cpu_s"))


def job_runs(d: Path, job) -> list:
    plan = load(plan_in(d))
    for j in plan["jobs"]:
        if int(j["job"]) == int(job):
            return list(j["runs"])
    raise SystemExit(f"no job {job} in the plan")


def ckpt_progress(d: Path, job) -> dict:
    done = done_ids(runs_dir(d, job))
    out = {}
    for r in job_runs(d, job):
        pr = row_progress(d / "ckpt" / r)
        if r in done:
            pr = dict(pr, done=True)
        out[r] = pr
    return out


def chain_ledger(d: Path, job) -> list:
    p = d / "chain" / f"job-{job}.csv"
    if not p.exists():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def chain_verdict(before: dict, after: dict, elapsed_s: float, rc: int, ledger: list, min_s: float,
                  short_max: int = 3, max_jobs: int = 40) -> str:
    """continue, done, or stop: <why>. Progress is any unfinished row with more calls in its newest checkpoint than
    at the job's start, or a row finished. A job without progress that ran at least ``min_s`` stops the chain (the
    rows stall: a refusal, a crash or a decision too long for a job); a shorter one (preempted, a failed GP check, a
    node problem) may repeat up to ``short_max`` times in a row."""
    left = [r for r, p in after.items() if not p.get("done")]
    if not left:
        return "done"
    if len(ledger) + 1 >= max_jobs:
        return f"stop: {len(ledger) + 1} jobs in this chain (CHAIN_MAX {max_jobs})"
    advanced = [r for r in after if (after[r].get("done") and not before.get(r, {}).get("done"))
                or int(after[r].get("n_calls") or 0) > int(before.get(r, {}).get("n_calls") or 0)]
    if advanced:
        return "continue"
    if elapsed_s >= min_s:
        return (f"stop: no row advanced in {elapsed_s / 3600:.1f} h (exit {rc}); see the job's log and "
                "runs/*.errors.jsonl")
    short = 1
    for row in reversed(ledger):
        if str(row.get("verdict", "")).startswith("continue (short") or str(row.get("verdict", "")) == "short":
            short += 1
        else:
            break
    if short > short_max:
        return f"stop: {short} short jobs in a row without progress (exit {rc})"
    return f"continue (short job without progress, {short} of {short_max})"


CKPT_LIST = ["run_id", "job", "slurm_job", "n_calls", "day", "why", "written_utc", "file", "bytes", "sha256",
             "copies"]


def keep_checkpoints(d: Path, job, after: dict, slurm_job: str) -> list:
    """List every checkpoint the job's rows wrote and kept (ckpt/<run id>/keep/call<N>.bin, twin/checkpoint.py) that
    CHECKPOINTS.csv does not list yet, with its size and sha256 (CLAUDE.md's ORC provenance rules: restart and
    checkpoint files are kept). A row whose code keeps only the rolling files gets its newest one hard-linked into
    keep/ here, so each job leaves at least one."""
    p = d / "CHECKPOINTS.csv"
    listed = set()
    if p.exists():
        with open(p, newline="") as fh:
            listed = {r["file"] for r in csv.DictReader(fh)}
    kept = []
    for r, pr in after.items():
        rd = d / "ckpt" / r
        src = rd / (pr.get("file") or "")
        if pr.get("file") and pr.get("file") != "DONE.json" and src.is_file():
            dst = rd / "keep" / f"call{int(pr['n_calls']):07d}.bin"
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                try:
                    os.link(src, dst)
                except OSError:
                    dst.write_bytes(src.read_bytes())
        for f in sorted((rd / "keep").glob("call*.bin")):
            rel = str(f.relative_to(d))
            if rel in listed:
                continue
            h = ckpt_header(f) or {}
            kept.append(dict(run_id=r, job=job, slurm_job=h.get("job") or slurm_job, n_calls=h.get("n_calls"),
                             day=h.get("day"), why=h.get("why"), written_utc=h.get("written_utc"), file=rel,
                             bytes=f.stat().st_size, sha256=sha256(f),
                             copies="ORC working space; the lab's archive after orc.sh pack-ckpt"))
    if kept:
        new = not p.exists()
        with open(p, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=CKPT_LIST)
            if new:
                w.writeheader()
            w.writerows(kept)
    return kept


def cmd_chain_gate(d: Path, job) -> str:
    """At the start of a chained job: go, or end: <why> (the plan job's chain has ended, or its rows are done)."""
    led = chain_ledger(d, job)
    last = str(led[-1]["verdict"]) if led else ""
    if last.startswith("done") or last.startswith("stop"):
        return f"end: the chain ended ({last})"
    pr = ckpt_progress(d, job)
    if pr and all(p.get("done") for p in pr.values()):
        return "end: every row of this job is done"
    return "go"


def cmd_chain(d: Path, job, start: str, rc: str, before_json: str):
    before = load(before_json) if before_json and Path(before_json).exists() else {}
    after = ckpt_progress(d, job)
    slurm_job = os.environ.get("SLURM_JOB_ID") or "nojob"
    kept = keep_checkpoints(d, job, after, slurm_job)
    t0 = int(start)
    now = datetime.now(timezone.utc)
    elapsed = max(0.0, now.timestamp() - t0)
    cpus = int(os.environ.get("SLURM_CPUS_PER_TASK") or os.environ.get("CPUS") or 1)
    ledger = chain_ledger(d, job)
    every = float(os.environ.get("TWIN_CKPT_EVERY_S") or 1800)
    min_s = float(os.environ.get("CHAIN_MIN_S") or (2 * every + 1800))
    verdict = chain_verdict(before, after, elapsed, int(rc or 0), ledger, min_s,
                            int(os.environ.get("CHAIN_SHORT_MAX") or 3), int(os.environ.get("CHAIN_MAX") or 40))
    days = [p.get("day") for p in after.values() if p.get("day") is not None]
    line = dict(slurm_job=slurm_job, array_task=os.environ.get("SLURM_ARRAY_TASK_ID"),
                restart=os.environ.get("SLURM_RESTART_COUNT"),
                start_utc=datetime.fromtimestamp(t0, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                end_utc=now.strftime("%Y-%m-%dT%H:%M:%SZ"), elapsed_s=round(elapsed), cpus=cpus,
                core_h=round(elapsed * cpus / 3600.0, 3), rc=rc, rows=len(after),
                rows_done=sum(1 for p in after.values() if p.get("done")),
                calls_before=sum(int(p.get("n_calls") or 0) for p in before.values()),
                calls_after=sum(int(p.get("n_calls") or 0) for p in after.values()),
                max_day=max(days) if days else "", verdict=verdict)
    p = d / "chain" / f"job-{job}.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    new = not p.exists()
    with open(p, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=LEDGER)
        if new:
            w.writeheader()
        w.writerow(line)
    total = sum(float(r["core_h"]) for r in ledger) + line["core_h"]
    print(f"chain job {job}: {len(ledger) + 1} job(s), {total:.1f} core-hours so far; kept {len(kept)} "
          f"checkpoint(s); {verdict}", file=sys.stderr)
    print(verdict.split(":")[0].split(" (")[0])


def cmd_chain_status(d: Path):
    plan = load(plan_in(d))
    print("| Job | Jobs in chain | Core-hours | Rows done | Row: day (calls) | Last verdict |")
    print("|---|---|---|---|---|---|")
    tot = 0.0
    for j in plan["jobs"]:
        k = int(j["job"])
        led = chain_ledger(d, k)
        ch = sum(float(r["core_h"]) for r in led)
        tot += ch
        pr = ckpt_progress(d, k)
        rows = "; ".join(f"{r.split('_s')[-1]}: {'done' if p.get('done') else p.get('day')} ({p.get('n_calls')})"
                         for r, p in pr.items())
        print(f"| {k} | {len(led)} | {ch:.1f} | {sum(1 for p in pr.values() if p.get('done'))}/{len(pr)} | {rows} | "
              f"{led[-1]['verdict'] if led else '-'} |")
    print(f"\n{tot:.1f} core-hours across every chain so far (elapsed times CPUs of each job, from the ledgers; "
          "sacct -j <ids> -o JobID,Elapsed,AllocCPUS,CPUTimeRAW checks them)")


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    c = argv[0]
    if c == "name":
        print(name_of(argv[1]))
    elif c == "tree":
        print(load(argv[1])["code_tree"])
    elif c == "jobs":
        # the plan jobs that need a worktree; with TIERS or JOBS (as todo), only those, so a TIERS=1,2 submit
        # doesn't check out tier 3's worktrees too (issue 72, 2026-12-29: file-count limits)
        print(" ".join(str(j["job"]) for j in load(argv[1])["jobs"] if wanted(j)))
    elif c == "todo":
        ex = argv[argv.index("--exclude") + 1] if "--exclude" in argv else ""
        cmd_todo(Path(argv[1]), ex)
    elif c == "status":
        cmd_status(Path(argv[1]))
    elif c == "provenance":
        cmd_provenance(Path(argv[1]), argv[2], argv[3:])
    elif c == "manifest":
        cmd_manifest(Path(argv[1]))
    elif c == "scrub":
        return cmd_scrub(Path(argv[1]))
    elif c == "hours":
        cmd_hours(argv[1])
    elif c == "seconds":
        print(slurm_seconds(argv[1]))
    elif c == "ckpt-progress":
        print(json.dumps(ckpt_progress(Path(argv[1]), argv[2]), indent=1))
    elif c == "chain":
        cmd_chain(Path(argv[1]), argv[2], argv[3], argv[4], argv[5] if len(argv) > 5 else "")
    elif c == "chain-status":
        cmd_chain_status(Path(argv[1]))
    elif c == "chain-gate":
        print(cmd_chain_gate(Path(argv[1]), argv[2]))
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
