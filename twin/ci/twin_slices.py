"""The CNT twin's compute slices on GitHub Actions or ORC: the helper twin/ci/twin-slices.yml and
twin/orc/twin_slices.sbatch run. Ported from byu-vcl's ``vertical-lab/ci/twin_slices.py`` (round 6). Standard library
only, so the plan and fold steps need no numerical packages. Run from the repository's root.

    python twin/ci/twin_slices.py jobs PLAN                # JSON list of the plan's jobs that still have runs without
                                                           # a row on this checkout (the workflow's matrix)
    python twin/ci/twin_slices.py ids PLAN JOB             # the job's run ids, one a line (for ``twin.bench ids``)
    python twin/ci/twin_slices.py check-tree PLAN          # exit 1 unless the code at HEAD is the code the plan was
                                                           # made for (its timings and rows belong to that code)
    python twin/ci/twin_slices.py done-ids                 # the run ids with a row on this checkout, one a line
    python twin/ci/twin_slices.py manifest PLAN JOB LOG STAGE [BEFORE]   # after ``twin.bench ids``: what became of
                                                           # each of the job's runs, and the files to upload, staged
                                                           # under STAGE in the layout of twin/out/bench
    python twin/ci/twin_slices.py fold ARTIFACTS PLAN [RUN]   # merge every job's staged rows into twin/out/bench
                                                           # (runs/<experiment>.slice-<plan>-<job>.jsonl, one line per
                                                           # run id) and write the wave's status

A job's slice is ``<plan>-<job>`` (``twin.bench ids --slice full-7``), so its rows go to
``twin/out/bench/runs/<experiment>.slice-full-7.jsonl``: the same file in every wave, and never another job's.

**What differs from byu-vcl's.** Rows here are atomic (a run is whole or absent): the twin's rows are minutes to
hours long, so instead of checkpoints a job stops starting runs when its hours are up and the next wave (or the
next ORC submit) carries the rest. ``twin.bench plan`` keeps any run whose estimate exceeds a job's hours out of a
GitHub plan (``too_long``); ORC runs those with a longer time limit.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "twin" / "out" / "bench"
RUNS, SLICES = OUT / "runs", OUT / "slices"
CODE_PATHS = ("twin", "simulation/campaign")
NOT_CODE = ("twin/out/", "twin/ci/", "twin/orc/", "twin/tests/", "twin/report/", "simulation/campaign/out/",
            # tools that read rows but never make them (figures, sizing, the decision-cost benchmark)
            "twin/figures/", "twin/econ_out/", "twin/sizing.py", "twin/bench_figures.py", "twin/decision_cost.py")


def load_plan(path) -> dict:
    p = Path(path)
    if not p.is_absolute() and not p.exists():
        p = ROOT / path
    return json.loads(p.read_text())


def plan_name(plan: dict, path) -> str:
    return plan.get("name") or Path(path).stem


def _row_lines(p: Path) -> list:
    if not p.exists():
        return []
    return [l for l in p.read_text().splitlines() if l.strip()]


def rid_of(line: str) -> str | None:
    try:
        return json.loads(line).get("run_id")
    except json.JSONDecodeError:
        return None


def done_ids(runs_dir: Path = RUNS) -> set:
    """Run ids with a row anywhere under runs/ (errors are not rows)."""
    out = set()
    if not runs_dir.exists():
        return out
    for p in sorted(runs_dir.glob("*.jsonl")):
        if p.name.endswith(".errors.jsonl"):
            continue
        for line in _row_lines(p):
            r = rid_of(line)
            if r:
                out.add(r)
    return out


def job_of(plan: dict, job: int) -> dict:
    for j in plan["jobs"]:
        if int(j["job"]) == int(job):
            return j
    raise SystemExit(f"no job {job} in the plan")


def code_tree(rev: str = "HEAD") -> str | None:
    """twin.repro.code_tree without numpy: sha256 of ``git ls-tree -r`` over the code files, first 16 hex digits."""
    ls = subprocess.run(["git", "ls-tree", "-r", rev, "--", *CODE_PATHS], capture_output=True, text=True,
                        cwd=ROOT).stdout.rstrip()
    keep = [l for l in ls.splitlines() if "\t" in l and _is_code(l.split("\t", 1)[1])]
    return hashlib.sha256("\n".join(keep).encode()).hexdigest()[:16] if keep else None


def _is_code(path: str) -> bool:
    return not (path.startswith(NOT_CODE) or path.endswith((".md", ".png", ".svg", ".gif", ".mp4"))
                or "__pycache__" in path)


def cmd_jobs(path):
    plan = load_plan(path)
    done = done_ids()
    print(json.dumps([j["job"] for j in plan["jobs"] if any(r not in done for r in j["runs"])]))


def cmd_ids(path, job):
    for r in job_of(load_plan(path), job)["runs"]:
        print(r)


def cmd_check_tree(path) -> int:
    plan = load_plan(path)
    tree = code_tree()
    if tree != plan["code_tree"]:
        print(f"the code at HEAD is {tree}, the plan was made for {plan['code_tree']}: its time estimates and the "
              f"rows it describes belong to that code; re-cut the plan (python -m twin.bench plan ...)")
        return 1
    print(f"the code at HEAD is the plan's ({tree})")
    return 0


def cmd_done():
    for r in sorted(done_ids()):
        print(r)


def cmd_manifest(path, job, log, stage, before=None):
    """What became of each of the job's runs in this wave (a row, not started, or neither: an error, or the job
    ended first), written with the files to upload to ``stage`` (``runs/`` and ``slices/<plan>/job-<job>/``)."""
    plan = load_plan(path)
    name = plan_name(plan, path)
    j = job_of(plan, job)
    slice_k = f"{name}-{job}"
    mine = set(j["runs"])
    prior = set(Path(before).read_text().split()) if before and Path(before).exists() else set()
    rows, files = {}, []
    for p in sorted(RUNS.glob(f"*.slice-{slice_k}.jsonl")):
        files.append(p)
        if p.name.endswith(".errors.jsonl"):
            continue
        for line in _row_lines(p):
            r = rid_of(line)
            if r in mine:
                rows[r] = p.name
    errors = []
    for p in sorted(RUNS.glob(f"*.slice-{slice_k}.errors.jsonl")):
        for line in _row_lines(p):
            e = json.loads(line)
            errors.append([e.get("run_id"), ((e.get("error") or "").strip().splitlines() or [""])[-1][:300]])
    text = Path(log).read_text() if log and Path(log).exists() else ""
    not_started = {l.split(":", 1)[0].strip() for l in text.splitlines() if l.rstrip().endswith("not started "
                                                                                                  "(the slice's hours are up)")}
    # a row that saved its checkpoint and stopped (twin/checkpoint.py; chained plans, twin/orc/orc.sh)
    suspended = {l.split(":", 1)[0].strip() for l in text.splitlines()
                 if l.rstrip().endswith("its checkpoint resumes it")}
    status = {}
    for r in j["runs"]:
        if r in prior:
            status[r] = "row (an earlier wave)"
        elif r in rows:
            status[r] = "row"
        elif r in suspended:
            status[r] = "suspended (its checkpoint resumes it)"
        elif r in not_started:
            status[r] = "not started"
        else:
            status[r] = "no row"
    m = dict(plan=name, job=int(job), slice=slice_k, runs=status, errors=errors,
             n_rows=sum(1 for v in status.values() if v == "row"),
             n_waiting=sum(1 for v in status.values() if not v.startswith("row")))
    st = Path(stage)
    jd = st / "slices" / name / f"job-{job}"
    jd.mkdir(parents=True, exist_ok=True)
    (st / "runs").mkdir(parents=True, exist_ok=True)
    for p in files:
        shutil.copyfile(p, st / "runs" / p.name)
    src = SLICES / name / f"job-{job}"
    if src.exists():
        for p in src.iterdir():
            if p.is_file():
                shutil.copyfile(p, jd / p.name)
    (jd / "manifest.json").write_text(json.dumps(m, indent=1) + "\n")
    print(json.dumps({k: m[k] for k in ("plan", "job", "n_rows", "n_waiting")}))


def merge_rows(src: Path, dst: Path) -> tuple:
    """Lines of ``src`` added to ``dst`` (created if need be), one per run id, those already in ``dst`` kept."""
    have = {}
    for line in _row_lines(dst):
        have.setdefault(rid_of(line), line)
    out = list(have.values())
    new = 0
    for line in _row_lines(src):
        r = rid_of(line)
        if r is None or r in have:
            continue
        have[r] = line
        out.append(line)
        new += 1
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("".join(l + "\n" for l in out))
    return new, len(out)


def cmd_fold(artifacts, path, run=None) -> int:
    """Every job's staged rows (``rows-<plan>-<job>`` artifacts, or ORC's stage directories) merged into this
    checkout, and the wave's status written to ``slices/<plan>/status.md`` (also printed)."""
    plan = load_plan(path)
    name = plan_name(plan, path)
    art = Path(artifacts)
    lines, n_new = [], 0
    for d in sorted(p for p in art.iterdir() if p.is_dir()) if art.exists() else []:
        for src in sorted((d / "runs").glob("*.jsonl")) if (d / "runs").exists() else []:
            if src.name.endswith(".errors.jsonl"):
                dst = RUNS / src.name
                have = _row_lines(dst)
                add = [l for l in _row_lines(src) if l not in set(have)]
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text("".join(l + "\n" for l in have + add))
                continue
            new, tot = merge_rows(src, RUNS / src.name)
            n_new += new
            lines.append(f"{d.name}: {src.name}: {new} new rows ({tot} in the file)")
        sd = d / "slices"
        if sd.exists():
            for src in sorted(sd.rglob("*")):
                if src.is_file():
                    dst = SLICES / src.relative_to(sd)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, dst)
    done = done_ids()
    left = [(j["job"], r) for j in plan["jobs"] for r in j["runs"] if r not in done]
    n_all = sum(len(j["runs"]) for j in plan["jobs"])
    S = [f"# Plan `{name}`: status after {run or '(local)'}", "",
         f"{n_all - len(left)} of {n_all} runs have rows ({n_new} new in this wave); {len(left)} left. "
         "Everything is simulated.", ""]
    if left:
        S += ["**To carry on:** dispatch the workflow again with the same branch and plan (or, on ORC, submit the "
              "plan again): each job runs the runs it has left.", "", "| Job | Run |", "|---|---|"]
        S += [f"| {j} | `{r}` |" for j, r in left[:200]]
        S.append("")
    if plan.get("too_long"):
        S += [f"{len(plan['too_long'])} runs are longer than a job's hours and are not in this plan (ORC runs them).", ""]
    S += ["## Files", ""] + [f"* {x}" for x in lines]
    txt = "\n".join(S) + "\n"
    (SLICES / name).mkdir(parents=True, exist_ok=True)
    (SLICES / name / "status.md").write_text(txt)
    print(txt)
    return 0


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    c = argv[0]
    if c == "jobs":
        return cmd_jobs(argv[1]) or 0
    if c == "ids":
        return cmd_ids(argv[1], int(argv[2])) or 0
    if c == "check-tree":
        return cmd_check_tree(argv[1])
    if c == "done-ids":
        return cmd_done() or 0
    if c == "manifest":
        return cmd_manifest(argv[1], int(argv[2]), argv[3], argv[4], argv[5] if len(argv) > 5 else None) or 0
    if c == "fold":
        return cmd_fold(argv[1], argv[2], argv[3] if len(argv) > 3 else None)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
