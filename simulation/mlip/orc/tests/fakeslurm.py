#!/usr/bin/env python3
"""A fake Slurm for testing run 11's ORC scripts on the runner: sbatch, squeue, sacct, scontrol and scancel
keep their state in FAKESLURM_DIR, and `fakeslurm.py run` plays the scheduler, running every job whose
dependency is met, one array task at a time, on the CPU, with its time limit.

What it copies from Slurm (enough for orc_mlip.sh and the sbatch scripts):
  - sbatch: --parsable, --job-name, --time, --output (%x %j %A %a), --array (0-7, 2-3, 0), --dependency
    (afterok, afterany, aftercorr; one job id), --kill-on-invalid-dep, --export=ALL; #SBATCH lines in the script
    as defaults; --gpus and the rest are recorded and ignored.
  - dependencies: afterok waits for every task of the job to complete with exit 0; afterany for every task to
    end; aftercorr for the task with the same index. A dependency that can never be met cancels the job when
    --kill-on-invalid-dep=yes (reason DependencyNeverSatisfied), else leaves it pending with that reason.
  - each task runs `bash SCRIPT` in the submit directory with the submit environment plus SLURM_JOB_ID,
    SLURM_ARRAY_JOB_ID, SLURM_ARRAY_TASK_ID, SLURM_JOB_NAME, SLURM_JOB_PARTITION, SLURM_JOB_END_TIME, ...; past
    its time limit it gets SIGTERM, then SIGKILL 10 s later, and ends as TIMEOUT.
  - squeue (-h, --me, -n, -j, -r, -o with %i %T %r %L %j %M %l %q %R), sacct (-X -n -P -j -o JobID,JobName,State,
    ExitCode,Reason,Elapsed,Partition,NodeList), scontrol write batch_script / show node, scancel.
"""
from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

D = Path(os.environ.get("FAKESLURM_DIR", "/tmp/fakeslurm"))
JOBS = D / "jobs"
TERMINAL = {"COMPLETED", "FAILED", "CANCELLED", "TIMEOUT"}


def load(jid: str) -> dict:
    return json.loads((JOBS / f"{jid}.json").read_text())


def save(job: dict) -> None:
    JOBS.mkdir(parents=True, exist_ok=True)
    tmp = JOBS / f"{job['id']}.json.tmp"
    tmp.write_text(json.dumps(job, indent=1))
    os.replace(tmp, JOBS / f"{job['id']}.json")


def all_jobs() -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(JOBS.glob("*.json"), key=lambda p: int(p.stem))] \
        if JOBS.exists() else []


def secs(t: str) -> int:
    d = 0
    if "-" in t:
        d, t = t.split("-", 1)
    p = [int(x) for x in t.split(":")]
    while len(p) < 3:
        p.insert(0, 0)
    return int(d) * 86400 + p[0] * 3600 + p[1] * 60 + p[2]


def hms(s: int) -> str:
    s = max(0, int(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def tasks_of(spec: str | None) -> list[str]:
    if not spec:
        return ["-"]
    out = []
    for part in spec.split("%")[0].split(","):
        if "-" in part:
            a, b = part.split("-")
            out += [str(i) for i in range(int(a), int(b) + 1)]
        else:
            out.append(part)
    return out


# ------------------------------------------------------------------------------------------------------ sbatch
def sbatch(argv: list[str]) -> int:
    opts, script, rest = {}, None, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if script is None and a.startswith("-"):
            if "=" in a:
                k, v = a.split("=", 1)
            elif a in ("--parsable",):
                k, v = a, "1"
            else:
                k, v = a, argv[i + 1]
                i += 1
            opts[k.lstrip("-")] = v
        elif script is None:
            script = a
        else:
            rest.append(a)
        i += 1
    text = Path(script).read_text()
    for line in text.splitlines():   # #SBATCH defaults
        m = re.match(r"#SBATCH\s+--([\w-]+)(?:=(\S+))?", line)
        if m and m.group(1) not in opts:
            opts[m.group(1)] = m.group(2) or "1"
    D.mkdir(parents=True, exist_ok=True)
    nid = D / "next_id"
    jid = int(nid.read_text()) if nid.exists() else 7000001
    nid.write_text(str(jid + 1))
    dep = opts.get("dependency", "")
    tasks = tasks_of(opts.get("array"))
    job = {"id": str(jid), "name": opts.get("job-name", Path(script).name), "script": text, "script_path": script,
           "args": rest, "cwd": os.getcwd(), "env": dict(os.environ), "array": opts.get("array"),
           "time_s": secs(opts.get("time", "01:00:00")), "output": opts.get("output", "slurm-%j.out"),
           "dependency": dep, "kill_invalid": opts.get("kill-on-invalid-dep", "no") == "yes",
           "gpus": opts.get("gpus"), "submitted": time.time(),
           "tasks": {t: {"state": "PENDING", "reason": "Dependency" if dep else "None"} for t in tasks}}
    save(job)
    print(f"{jid}" if "parsable" in opts else f"Submitted batch job {jid}")
    return 0


# ------------------------------------------------------------------------------------------------- dependencies
def dep_status(job: dict, task: str) -> str:
    """ready, wait or never."""
    dep = job["dependency"]
    if not dep:
        return "ready"
    m = re.match(r"(afterok|afterany|aftercorr|afternotok):(\d+)", dep)
    if not m:
        return "never"
    kind, other = m.groups()
    try:
        o = load(other)
    except FileNotFoundError:
        return "never"
    states = {t: v["state"] for t, v in o["tasks"].items()}
    if kind == "aftercorr":
        st = states.get(task)
        if st is None:
            return "never"
        return "ready" if st == "COMPLETED" else ("never" if st in TERMINAL else "wait")
    if not all(s in TERMINAL for s in states.values()):
        if kind == "afterok" and any(s in TERMINAL - {"COMPLETED"} for s in states.values()):
            return "never"
        return "wait"
    if kind == "afterany":
        return "ready"
    if kind == "afterok":
        return "ready" if all(s == "COMPLETED" for s in states.values()) else "never"
    return "ready" if any(s != "COMPLETED" for s in states.values()) else "never"


def out_name(job: dict, task: str) -> Path:
    o = job["output"].replace("%x", job["name"]).replace("%j", job["id"]).replace("%A", job["id"]) \
        .replace("%a", task if task != "-" else "4294967294")
    p = Path(o)
    return p if p.is_absolute() else Path(job["cwd"]) / p


def run_task(job: dict, task: str) -> None:
    env = dict(job["env"])
    start = time.time()
    env.update({"SLURM_JOB_ID": job["id"], "SLURM_JOB_NAME": job["name"], "SLURM_JOB_PARTITION": "fake-m13l",
                "SLURM_JOB_QOS": "fake", "SLURM_CLUSTER_NAME": "fakeorc", "SLURM_JOB_NODELIST": "fakenode1",
                "SLURMD_NODENAME": "fakenode1", "SLURM_CPUS_PER_TASK": "2",
                "SLURM_JOB_END_TIME": str(int(start + job["time_s"])), "SLURM_SUBMIT_DIR": job["cwd"],
                "SLURM_JOB_DEPENDENCY": job["dependency"] or ""})
    if task != "-":
        env.update({"SLURM_ARRAY_JOB_ID": job["id"], "SLURM_ARRAY_TASK_ID": task})
    out = out_name(job, task)
    job["tasks"][task].update(state="RUNNING", reason="None", start=start)
    save(job)
    with open(out, "a") as fh:
        p = subprocess.Popen(["bash", job["script_path"], *job["args"]], cwd=job["cwd"], env=env, stdout=fh,
                             stderr=subprocess.STDOUT, start_new_session=True)
        state = None
        try:
            rc = p.wait(timeout=job["time_s"])
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGTERM)
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            rc, state = 0, "TIMEOUT"
            fh.write(f"slurmstepd: *** JOB {job['id']} CANCELLED DUE TO TIME LIMIT ***\n")
    job = load(job["id"])
    job["tasks"][task].update(state=state or ("COMPLETED" if rc == 0 else "FAILED"), exit=f"{rc}:0",
                              end=time.time())
    save(job)


def run_all(max_loops: int = 1000) -> int:
    """The scheduler: run what is ready (lowest job id first), cancel what can never run, until nothing moves."""
    for _ in range(max_loops):
        moved = False
        for job in all_jobs():
            for task, t in job["tasks"].items():
                if t["state"] != "PENDING":
                    continue
                st = dep_status(job, task)
                if st == "never":
                    if job["kill_invalid"]:
                        t.update(state="CANCELLED", reason="DependencyNeverSatisfied", exit="0:0", end=time.time())
                        moved = True
                    else:
                        t["reason"] = "DependencyNeverSatisfied"
                    save(job)
                elif st == "ready":
                    print(f"fakeslurm: running {job['name']} {job['id']} task {task}", flush=True)
                    run_task(job, task)
                    moved = True
                    break   # reload states after every task
            if moved:
                break
        if not moved:
            left = [(j["name"], j["id"]) for j in all_jobs() for t in j["tasks"].values() if t["state"] == "PENDING"]
            print(f"fakeslurm: idle; {len(left)} task(s) pending" + (f" ({sorted(set(left))})" if left else ""))
            return 0
    return 1


# ---------------------------------------------------------------------------------------------- squeue / sacct
def parse(argv: list[str], flags=("-h", "--noheader", "-r", "--array", "--me")) -> dict:
    o, i = {}, 0
    while i < len(argv):
        a = argv[i]
        if a in flags:
            o[a] = True
        elif "=" in a and a.startswith("--"):
            k, v = a.split("=", 1)
            o[k] = v
        else:
            o[a] = argv[i + 1] if i + 1 < len(argv) else ""
            i += 1
        i += 1
    return o


def squeue(argv: list[str]) -> int:
    o = parse(argv)
    fmt = o.get("-o") or o.get("--format") or "%.18i %.9P %.8j %.8T %.10M %.9l %R"
    ids = set((o.get("-j") or o.get("--jobs") or "").split(",")) - {""}
    name = o.get("-n") or o.get("--name")
    rows = []
    for job in all_jobs():
        if (ids and job["id"] not in ids) or (name and job["name"] != name):
            continue
        live = [(t, v) for t, v in job["tasks"].items() if v["state"] in ("PENDING", "RUNNING")]
        if not live:
            continue
        if "-r" not in o and job["array"]:
            pend = [t for t, v in live if v["state"] == "PENDING"]
            run = [(t, v) for t, v in live if v["state"] == "RUNNING"]
            groups = [(f"{job['id']}_{t}", v) for t, v in run]
            if pend:
                groups.append((f"{job['id']}_[{pend[0]}-{pend[-1]}]", job["tasks"][pend[0]]))
        else:
            groups = [(f"{job['id']}_{t}" if t != "-" else job["id"], v) for t, v in live]
        for jid, v in groups:
            left = job["time_s"] - (time.time() - v["start"]) if v["state"] == "RUNNING" else job["time_s"]
            vals = {"i": jid, "T": v["state"], "r": v.get("reason", "None"), "L": hms(left), "j": job["name"],
                    "M": hms(time.time() - v["start"]) if v["state"] == "RUNNING" else "0:00", "l": hms(job["time_s"]),
                    "q": "fake", "R": "fakenode1" if v["state"] == "RUNNING" else f"({v.get('reason')})", "P": "fake"}
            rows.append(re.sub(r"%\.?\d*([a-zA-Z])", lambda m: str(vals.get(m.group(1), "?")), fmt))
    if "-h" not in o and "--noheader" not in o:
        print(fmt)
    print("\n".join(rows)) if rows else None
    return 0


def sacct(argv: list[str]) -> int:
    o = parse(argv, ("-X", "-n", "--noheader", "-P", "--parsable2", "--allusers", "-a"))
    fields = (o.get("-o") or o.get("--format") or "JobID,JobName,State,ExitCode").split(",")
    ids = set((o.get("-j") or o.get("--jobs") or "").split(",")) - {""}
    sep = "|" if "-P" in o or "--parsable2" in o else " "
    for job in all_jobs():
        if ids and job["id"] not in ids:
            continue
        pend = [t for t, v in job["tasks"].items() if v["state"] == "PENDING"]
        for t, v in job["tasks"].items():
            if v["state"] == "PENDING":
                continue
            jid = f"{job['id']}_{t}" if t != "-" else job["id"]
            el = (v.get("end", time.time()) - v.get("start", v.get("end", time.time())))
            vals = {"jobid": jid, "jobname": job["name"], "state": v["state"], "exitcode": v.get("exit", "0:0"),
                    "reason": v.get("reason", "None"), "elapsed": hms(el), "partition": "fake-m13l",
                    "nodelist": "fakenode1", "qos": "fake"}
            print(sep.join(str(vals.get(f.split("%")[0].lower(), "")) for f in fields))
        if pend:
            jid = f"{job['id']}_[{pend[0]}-{pend[-1]}]" if job["array"] else job["id"]
            vals = {"jobid": jid, "jobname": job["name"], "state": "PENDING", "exitcode": "0:0",
                    "reason": job["tasks"][pend[0]].get("reason", "None"), "elapsed": "00:00:00"}
            print(sep.join(str(vals.get(f.split("%")[0].lower(), "")) for f in fields))
    return 0


def scontrol(argv: list[str]) -> int:
    if argv[:2] == ["write", "batch_script"]:
        Path(argv[3]).write_text(load(argv[2])["script"])
        return 0
    if argv[:2] == ["show", "node"]:
        print("NodeName=fakenode1 AvailableFeatures=fake,cpu Gres=gpu:fake:0 State=MIXED")
        return 0
    return 1


def scancel(argv: list[str]) -> int:
    for a in argv:
        if a.isdigit():
            job = load(a)
            for t in job["tasks"].values():
                if t["state"] in ("PENDING", "RUNNING"):
                    t.update(state="CANCELLED", exit="0:15", end=time.time())
            save(job)
    return 0


def main() -> int:
    cmd, argv = sys.argv[1], sys.argv[2:]
    return {"sbatch": sbatch, "squeue": squeue, "sacct": sacct, "scontrol": scontrol, "scancel": scancel,
            "run": lambda a: run_all()}[cmd](argv)


if __name__ == "__main__":
    sys.exit(main())
