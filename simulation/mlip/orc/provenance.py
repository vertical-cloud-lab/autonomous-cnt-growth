#!/usr/bin/env python3
"""Provenance for run 11's ORC jobs: what ran, where, from which commit and environment, on which inputs,
and what it wrote, with sizes and sha256 (CLAUDE.md, "ORC provenance and data retention"). Standard library only,
so it runs under any Python 3.8+ on a login node, a compute node or the runner.

Per run directory (one J1 run, one J1x/J2/J3 task, the J1 check, J0):

    provenance.py begin RUN --job j1c --campaign prod1 --lock LOCKFILE [--script FILE] [--resumed-from FILE]
                            [--seed S] [--input FILE ...]       open a segment (a j1c run has one per 24 h job)
    provenance.py cmd   RUN -- COMMAND ...                       record a command line before it runs
    provenance.py lock  RUN --lock LOCKFILE --name ENV           one more environment's lock in this segment (J0
                                                                 runs five conda environments)
    provenance.py end   RUN --exit CODE [--state STATE] [--input FILE ...] [--dropped "WHAT: WHY" ...]
                                                                 close the segment; hash every input and output;
                                                                 (re)write RUN/PROVENANCE.json

PROVENANCE.json holds the segments (job id, array task, partition, node type, UTC start and end, exit code, commit,
command lines, Slurm script, environment-lock hash, settings), every input and every output with its size and
sha256, the seeds and what was dropped and why. The environment lock (lib.sh's env_lock: pip freeze, conda list
--explicit, module list, CUDA and driver, GPU model) has no times, ids or node names in it, so equal environments
give equal hashes; it is stored once per hash as RUN/env_lock-<first 12 hex>.txt.

Campaign-level and data-handling tools:

    provenance.py scrub FILE ...          in place: home paths, the username, the numeric user id (in /run/user/<uid>,
                                          uid=, (<uid>) forms only, so numeric data is never touched) and full BYU
                                          hostnames (to the short name); binary files are left alone
    provenance.py scan PATH ...           report any of those left (text and binary); exit 1 if any
    provenance.py models DIR --out JSON   sha256 of every model file under DIR (the foundation-model caches)

pack.py turns the run records into a campaign's bundles and MANIFEST.csv.

Paths are written relative to a root, never absolute: repo:<path> (the clone), work:<path> (MLIP_WORK), run:<path>
(the run directory), or a scrubbed absolute path.
"""
from __future__ import annotations

import argparse
import datetime as dt
import getpass
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

SCHEMA = "cnt-orc-provenance/1"
PROV_DIR = ".prov"
NAME = "PROVENANCE.json"
# environment variables that change what a job computes or how fast; recorded per segment
SETTINGS = ("NVIDIA_TF32_OVERRIDE", "OMP_NUM_THREADS", "TF_FORCE_GPU_ALLOW_GROWTH", "TF_CPP_MIN_LOG_LEVEL",
            "DP_INTRA_OP_PARALLELISM_THREADS", "DP_INTER_OP_PARALLELISM_THREADS", "DEVICE", "CUDA_VISIBLE_DEVICES",
            "SET", "PACK", "PICK", "ENV", "PS", "CAMPAIGN", "TRAJEVERY", "RESTARTEVERY", "FRAMEPS", "MARGIN_S",
            "SLURM_CPUS_PER_TASK", "SLURM_MEM_PER_NODE", "SLURM_MEM_PER_CPU", "SLURM_GPUS", "SLURM_GPUS_ON_NODE",
            "SLURM_TIMELIMIT", "SLURM_JOB_DEPENDENCY")
SLURM = {"job_id": "SLURM_JOB_ID", "array_job_id": "SLURM_ARRAY_JOB_ID", "array_task_id": "SLURM_ARRAY_TASK_ID",
         "job_name": "SLURM_JOB_NAME", "partition": "SLURM_JOB_PARTITION", "qos": "SLURM_JOB_QOS",
         "cluster": "SLURM_CLUSTER_NAME", "nodelist": "SLURM_JOB_NODELIST", "restart_count": "SLURM_RESTART_COUNT"}
NUMERIC_DATA = (".lammpstrj", ".extxyz", ".xyz", ".data", ".npy", ".npz")


def utc(ts: float | None = None) -> str:
    return dt.datetime.fromtimestamp(time.time() if ts is None else ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def is_binary(path: Path) -> bool:
    with open(path, "rb") as fh:
        return b"\0" in fh.read(8192)


# ---------------------------------------------------------------------------------------------------- scrubbing
class Scrubber:
    """Private strings out of text: home paths, the username, the numeric user id and full hostnames.

    The user id is replaced only where it is clearly an id (/run/user/<uid>, uid=<uid>, (<uid>)), never as a bare
    number, because trajectories, logs and data files are full of numbers. MLIP_PRIVATE (comma-separated) adds
    strings for tests."""

    def __init__(self) -> None:
        self.home = os.path.expanduser("~").rstrip("/")
        try:
            self.user = os.environ.get("USER") or getpass.getuser()
        except Exception:  # noqa: BLE001 (no passwd entry in a container)
            self.user = ""
        self.uid = str(os.getuid())
        fq = {socket.getfqdn(), os.environ.get("HOSTNAME", ""), os.environ.get("SLURMD_NODENAME", "")}
        self.fqdns = sorted({h for h in fq if h and "." in h}, key=len, reverse=True)
        self.extra = [s for s in os.environ.get("MLIP_PRIVATE", "").split(",") if s]
        user = re.escape(self.user) if len(self.user) >= 3 else None
        self.subs: list[tuple[re.Pattern, str]] = []
        if self.home not in ("", "/"):
            self.subs.append((re.compile(re.escape(self.home) + r"(?=/|\b|$)"), "~"))
        self.subs += [(re.compile(r"/home/[^/\s\"'<>]+"), "~"),
                      (re.compile(r"/run/user/\d+"), "/run/user/<uid>"),
                      (re.compile(r"\buid[=: ]+" + self.uid + r"\b"), "uid=<uid>"),
                      (re.compile(r"\(" + self.uid + r"\)"), "(<uid>)")]
        if user:
            self.subs.append((re.compile(r"(?<![A-Za-z0-9_])" + user + r"(?![A-Za-z0-9_])"), "<user>"))
        for h in self.fqdns:
            self.subs.append((re.compile(re.escape(h)), h.split(".")[0]))
        self.subs.append((re.compile(r"\b([A-Za-z0-9-]+)(?:\.[A-Za-z0-9-]+)*\.byu\.edu\b"), r"\1"))
        for s in self.extra:
            self.subs.append((re.compile(re.escape(s)), "<private>"))

    def text(self, s: str) -> str:
        for pat, rep in self.subs:
            s = pat.sub(rep, s)
        return s

    def patterns(self, numeric: bool) -> list[tuple[str, re.Pattern]]:
        """What scan looks for. A bare uid is looked for only outside numeric data files."""
        pats = []
        if self.home not in ("", "/"):
            pats.append(("home path", re.compile(re.escape(self.home).encode())))
        pats += [("/home path", re.compile(rb"/home/[^/\s\"'<>]+/")), ("/run/user", re.compile(rb"/run/user/\d+"))]
        if len(self.user) >= 3:
            pats.append(("username", re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(self.user).encode()
                                                + rb"(?![A-Za-z0-9_])")))
        if not numeric:
            pats.append(("uid", re.compile(rb"(?<![0-9.])" + self.uid.encode() + rb"(?![0-9.])")))
        for h in self.fqdns:
            pats.append(("full hostname", re.compile(re.escape(h).encode())))
        pats.append(("full hostname", re.compile(rb"\b[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.byu\.edu\b")))
        for s in self.extra:
            pats.append(("private (test)", re.compile(re.escape(s).encode())))
        return pats


def scrub_file(path: Path, sc: Scrubber) -> bool:
    """Scrub one text file in place; True if it changed. Binary files are skipped (scan reports them)."""
    if is_binary(path):
        return False
    tmp = path.with_name(path.name + ".scrub")
    changed = False
    with open(path, encoding="utf-8", errors="surrogateescape", newline="") as fi, \
            open(tmp, "w", encoding="utf-8", errors="surrogateescape", newline="") as fo:
        for line in fi:
            new = sc.text(line)
            changed |= new != line
            fo.write(new)
    if changed:
        shutil.copymode(path, tmp)
        os.replace(tmp, path)
    else:
        tmp.unlink()
    return changed


def scan_file(path: Path, sc: Scrubber) -> list[str]:
    numeric = path.name.endswith(NUMERIC_DATA) or re.match(r"restart\.\d+$", path.name) is not None
    found = []
    pats = sc.patterns(numeric)
    with open(path, "rb") as fh:
        tail = b""
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            buf = tail + chunk
            for kind, pat in pats:
                if kind not in found and pat.search(buf):
                    found.append(kind)
            tail = buf[-256:]
    return found


def walk(paths) -> list[Path]:
    out = []
    for p in map(Path, paths):
        if p.is_dir():
            out += sorted(q for q in p.rglob("*") if q.is_file() and not q.is_symlink())
        elif p.is_file():
            out.append(p)
    return out


# --------------------------------------------------------------------------------------------------- run records
def roots() -> list[tuple[str, str]]:
    r = []
    for label, var in (("repo", "REPO"), ("work", "MLIP_WORK")):
        v = os.environ.get(var)
        if v:
            r.append((label, str(Path(v).resolve())))
    return r


def label(path: Path, run: Path) -> str:
    """repo:<rel>, work:<rel>, run:<rel> or a scrubbed absolute path."""
    p = str(Path(path).resolve()) if Path(path).exists() else str(path)
    for lab, root in [("run", str(run.resolve()))] + roots():
        if p == root or p.startswith(root + "/"):
            return f"{lab}:{os.path.relpath(p, root)}"
    return Scrubber().text(p)


def file_entry(path: Path, run: Path, name: str | None = None) -> dict:
    target = Path(path).resolve()
    e = {"path": name or label(Path(path), run), "bytes": target.stat().st_size, "sha256": sha256(target)}
    if Path(path).is_symlink():
        e["link_to"] = label(target, run)
    return e


def git_commit() -> dict:
    repo = os.environ.get("REPO")
    if not repo:
        return {}
    def g(*a):
        try:
            return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, timeout=60).stdout.strip()
        except Exception:  # noqa: BLE001
            return ""
    dirty = g("status", "--porcelain", "--untracked-files=no", "--", "simulation/mlip")
    return {"commit": g("rev-parse", "HEAD"), "dirty_simulation_mlip": bool(dirty),
            "remote": "https://github.com/vertical-cloud-lab/autonomous-cnt-growth"}


def node_info() -> dict:
    info = {"node": socket.gethostname().split(".")[0], "cpu": "", "cores": os.cpu_count()}
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                info["cpu"] = line.split(":", 1)[1].strip()
                break
        for line in open("/proc/meminfo"):
            if line.startswith("MemTotal"):
                info["mem_gb"] = round(int(line.split()[1]) / 1024 ** 2, 1)
                break
    except OSError:
        pass
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=60).stdout.strip().splitlines()
        if out:
            info["gpus"] = [x.strip() for x in out]
    except Exception:  # noqa: BLE001 (no GPU, no nvidia-smi)
        pass
    try:
        out = subprocess.run(["scontrol", "show", "node", info["node"], "-o"], capture_output=True, text=True,
                             timeout=60).stdout
        m = re.search(r"AvailableFeatures=(\S+)", out)
        if m:
            info["features"] = m.group(1)
        m = re.search(r"Gres=(\S+)", out)
        if m:
            info["gres"] = m.group(1)
    except Exception:  # noqa: BLE001
        pass
    return info


def prov_dir(run: Path) -> Path:
    d = run / PROV_DIR
    d.mkdir(parents=True, exist_ok=True)
    return d


def seg_id() -> str:
    j = os.environ.get("SLURM_JOB_ID") or f"local{os.getpid()}"
    t = os.environ.get("SLURM_ARRAY_TASK_ID")
    return f"{j}_{t}" if t is not None else j


def current_seg(run: Path) -> Path:
    return prov_dir(run) / f"segment-{seg_id()}.json"


def store_lock(lock: Path, run: Path) -> dict:
    """Scrub the lock (a pip freeze can hold a local path), hash it, keep one copy per hash."""
    tmp = run / ".env_lock.tmp"
    shutil.copyfile(lock, tmp)
    scrub_file(tmp, Scrubber())
    h = sha256(tmp)
    dest = run / f"env_lock-{h[:12]}.txt"
    if dest.exists():
        tmp.unlink()
    else:
        os.replace(tmp, dest)
    return {"path": f"run:{dest.name}", "sha256": h}


def cmd_begin(a) -> int:
    run = Path(a.run)
    run.mkdir(parents=True, exist_ok=True)
    seg = {"segment": seg_id(), "start_utc": utc(), "start_epoch": time.time(), "job": a.job,
           "campaign": a.campaign, "slurm": {k: os.environ.get(v) for k, v in SLURM.items() if os.environ.get(v)},
           "node": node_info(), **git_commit(), "commands": [],
           "submit_command": Scrubber().text(os.environ.get("MLIP_SUBMIT_CMD", "")) or None,
           "settings": {k: os.environ[k] for k in SETTINGS if k in os.environ},
           "time_limit": os.environ.get("MLIP_TIME_LIMIT")}
    if a.lock:
        seg["env_lock"] = store_lock(Path(a.lock), run)
    if a.script and Path(a.script).exists():
        dest = run / f"slurm_script-{seg_id()}.sh"
        shutil.copyfile(a.script, dest)
        scrub_file(dest, Scrubber())
        seg["slurm_script"] = file_entry(dest, run, f"run:{dest.name}")
    if a.resumed_from:
        seg["resumed_from"] = file_entry(Path(a.resumed_from), run)
    if a.seed is not None:
        seg["seed"] = a.seed
    seg["inputs_declared"] = [str(Path(p).resolve()) for p in (a.input or [])]
    current_seg(run).write_text(json.dumps(seg, indent=1))
    return 0


def cmd_lock(a) -> int:
    run = Path(a.run)
    f = current_seg(run)
    seg = json.loads(f.read_text()) if f.exists() else {"segment": seg_id(), "commands": []}
    e = store_lock(Path(a.lock), run)
    e["env"] = a.name
    seg.setdefault("env_locks", []).append(e)
    f.write_text(json.dumps(seg, indent=1))
    return 0


def cmd_cmd(a) -> int:
    run = Path(a.run)
    f = current_seg(run)
    seg = json.loads(f.read_text()) if f.exists() else {"segment": seg_id(), "commands": []}
    words = [w for w in a.command if w != "--"]
    seg.setdefault("commands", []).append({"utc": utc(), "argv": Scrubber().text(" ".join(map(shlex_quote, words)))})
    f.write_text(json.dumps(seg, indent=1))
    return 0


def shlex_quote(s: str) -> str:
    import shlex
    return shlex.quote(s)


def cmd_end(a) -> int:
    run = Path(a.run)
    f = current_seg(run)
    seg = json.loads(f.read_text()) if f.exists() else {"segment": seg_id(), "commands": []}
    end = time.time()
    seg.update({"end_utc": utc(end), "elapsed_s": round(end - seg.get("start_epoch", end), 1),
                "exit_code": a.exit, "state": a.state or ("ok" if a.exit == 0 else "failed")})
    seg["inputs_declared"] = sorted(set(seg.get("inputs_declared", []))
                                    | {str(Path(p).resolve()) for p in (a.input or [])})
    if a.dropped:
        seg["dropped"] = a.dropped
    f.write_text(json.dumps(seg, indent=1))
    write_record(run)
    return 0


def write_record(run: Path) -> dict:
    segs = []
    for p in sorted(prov_dir(run).glob("segment-*.json")):
        try:
            segs.append(json.loads(p.read_text()))
        except json.JSONDecodeError:
            continue
    segs.sort(key=lambda s: s.get("start_epoch", 0))
    inputs, seen = [], set()
    for s in segs:
        for p in s.get("inputs_declared", []):
            if p in seen or not Path(p).exists():
                continue
            seen.add(p)
            inputs.append(file_entry(Path(p), run))
    # a symlink inside the run directory (the model) is an input, not an output
    outputs = []
    for p in sorted(run.rglob("*")):
        rel = p.relative_to(run)
        if not p.is_file() or rel.parts[0] == PROV_DIR or rel.as_posix() == NAME or p.name.endswith(".scrub"):
            continue
        if p.is_symlink():
            t = str(p.resolve())
            if t not in seen:
                seen.add(t)
                inputs.append(file_entry(p, run, f"run:{rel.as_posix()}"))
            continue
        outputs.append(file_entry(p, run, rel.as_posix()))
    for s in segs:
        s.pop("start_epoch", None)
        s.pop("inputs_declared", None)
    last = segs[-1] if segs else {}
    rec = {"schema": SCHEMA, "campaign": last.get("campaign"), "job": last.get("job"), "run": run.name,
           "state": last.get("state"), "written_utc": utc(), "commit": last.get("commit"),
           "env_lock_sha256": sorted({s["env_lock"]["sha256"] for s in segs if s.get("env_lock")}
                                     | {e["sha256"] for s in segs for e in s.get("env_locks", [])}),
           "seeds": sorted({s["seed"] for s in segs if s.get("seed") is not None}),
           "segments": segs, "inputs": inputs, "outputs": outputs,
           "dropped": [d for s in segs for d in s.get("dropped", [])],
           "bytes_total": sum(o["bytes"] for o in outputs)}
    (run / NAME).write_text(json.dumps(rec, indent=1))
    return rec


def cmd_scrub(a) -> int:
    sc = Scrubber()
    n = sum(scrub_file(p, sc) for p in walk(a.paths))
    print(f"scrubbed {n} file(s)")
    return 0


def cmd_scan(a) -> int:
    sc = Scrubber()
    bad = 0
    for p in walk(a.paths):
        found = scan_file(p, sc)
        if found:
            bad += 1
            # the file's name only (its directory can hold the private string itself)
            print(f"PRIVATE {', '.join(found)}: {sc.text(str(p))}")
    print(f"scan: {bad} file(s) with private strings")
    return 1 if bad else 0


def cmd_models(a) -> int:
    """Every model file under the caches (DeepCNT-22 and the foundation models), with sha256."""
    rec = {"written_utc": utc(), "models": []}
    for d in a.dirs:
        d = Path(d).expanduser()
        if not d.exists():
            continue
        for p in sorted(q for q in d.rglob("*") if q.is_file() and not q.is_symlink()):
            if p.stat().st_size < 10_000 and p.suffix not in (".pb", ".pt", ".pth", ".ckpt", ".model"):
                continue  # caches keep small index and lock files; the weights are the big files
            rec["models"].append({"cache": Scrubber().text(str(d)), "path": str(p.relative_to(d)),
                                  "bytes": p.stat().st_size, "sha256": sha256(p)})
    Path(a.out).write_text(json.dumps(rec, indent=1))
    print(f"{len(rec['models'])} model files hashed into {Scrubber().text(a.out)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("begin")
    b.add_argument("run")
    b.add_argument("--job", required=True)
    b.add_argument("--campaign", default=os.environ.get("CAMPAIGN", ""))
    b.add_argument("--lock")
    b.add_argument("--script")
    b.add_argument("--resumed-from")
    b.add_argument("--seed")
    b.add_argument("--input", nargs="*")
    c = sub.add_parser("cmd")
    c.add_argument("run")
    c.add_argument("command", nargs=argparse.REMAINDER)
    k = sub.add_parser("lock")
    k.add_argument("run")
    k.add_argument("--lock", required=True)
    k.add_argument("--name", required=True)
    e = sub.add_parser("end")
    e.add_argument("run")
    e.add_argument("--exit", type=int, required=True)
    e.add_argument("--state")
    e.add_argument("--input", nargs="*")
    e.add_argument("--dropped", nargs="*")
    s = sub.add_parser("scrub")
    s.add_argument("paths", nargs="+")
    n = sub.add_parser("scan")
    n.add_argument("paths", nargs="+")
    m = sub.add_parser("models")
    m.add_argument("dirs", nargs="+")
    m.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    return {"begin": cmd_begin, "cmd": cmd_cmd, "lock": cmd_lock, "end": cmd_end, "scrub": cmd_scrub, "scan": cmd_scan,
            "models": cmd_models}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
