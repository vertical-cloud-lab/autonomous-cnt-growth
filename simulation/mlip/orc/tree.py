#!/usr/bin/env python3
"""A campaign's jobs as a dependency tree, with each job's Slurm state (orc_mlip.sh tree and status).

    python3 tree.py CAMPAIGN_DIR/jobs.csv [--json OUT]

Reads jobs.csv (orc_mlip.sh writes one row per submission), asks squeue (queued and running tasks, with the
reason a task waits) and sacct (finished tasks), and prints one line per job under the job it depends on:
its name, id, dependency type, array tasks counted by state, and the J1 check's verdict and reasons when the
check has run. Standard library only; prints job ids and states, never paths or user names.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path


def run(cmd: list[str]) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return r.stdout if r.returncode == 0 else ""


def states(ids: list[str]) -> dict[str, dict]:
    """Per job id: Counter of task states, pending reasons, exit codes."""
    out: dict[str, dict] = defaultdict(lambda: {"tasks": {}, "reasons": Counter(), "exit": Counter()})
    if not ids:
        return out
    joined = ",".join(ids)
    # finished (and running) tasks from sacct; a pending array shows as one line 123_[0-7], left to squeue
    acct = run(["sacct", "-X", "-n", "-P", "-j", joined, "-o", "JobID,State,ExitCode,Reason"]) \
        or run(["sacct", "-X", "-n", "-P", "-j", joined, "-o", "JobID,State,ExitCode"])
    for line in acct.splitlines():
        f = line.split("|")
        if len(f) < 3 or "[" in f[0]:
            continue
        jid, _, task = f[0].partition("_")
        st = f[1].split()[0] if f[1] else "?"
        out[jid]["tasks"][task or "-"] = st
        if f[2] and f[2] != "0:0":
            out[jid]["exit"][f[2]] += 1
        if len(f) > 3 and f[3] and f[3] != "None" and st != "COMPLETED":
            out[jid]["reasons"][f[3]] += 1
    # queued and running tasks, one line per task (-r), with the reason a pending task waits
    for line in run(["squeue", "-r", "-h", "-j", joined, "-o", "%i|%T|%r"]).splitlines():
        f = line.strip().split("|")
        if len(f) < 3:
            continue
        jid, _, task = f[0].partition("_")
        out[jid]["tasks"][task or "-"] = f[1]
        if f[1] == "PENDING" and f[2] not in ("", "None"):
            out[jid]["reasons"][f[2]] += 1
    return out


def summary(s: dict, array: str) -> str:
    c = Counter(s["tasks"].values())
    if not c:
        return "no state from Slurm (not submitted, or older than sacct keeps)"
    n = len(s["tasks"])
    parts = [f"{k} {v}" if n > 1 else k for k, v in sorted(c.items(), key=lambda kv: -kv[1])]
    txt = (f"{n} task{'s' if n > 1 else ''}: " if n > 1 or array not in ("", "none") else "") + ", ".join(parts)
    if s["reasons"]:
        txt += " (" + ", ".join(f"{r}" for r in s["reasons"]) + ")"
    if s["exit"]:
        txt += " exit " + ", ".join(f"{e} x{k}" for e, k in s["exit"].items())
    return txt


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs_csv")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    path = Path(a.jobs_csv)
    rows = list(csv.DictReader(open(path, newline="")))
    st = states(sorted({r["job_id"] for r in rows}))
    by_id = {r["job_id"]: r for r in rows}
    kids = defaultdict(list)
    roots = []
    for r in rows:
        m = re.match(r"(after\w*):(\d+)", r.get("dependency", ""))
        if m and m.group(2) in by_id:
            kids[m.group(2)].append(r)
        else:
            roots.append(r)
    lines = [f"campaign {rows[0]['campaign'] if rows else '?'}: {len(rows)} jobs"]
    tree = []

    def show(r, prefix, last, depth):
        dep = r.get("dependency", "none")
        dtype = dep.split(":")[0] if dep not in ("", "none") else ""
        name = r["what"]
        line = f"{name} {r['job_id']}" + (f" [{dtype}]" if dtype else "") + ": " + summary(st[r["job_id"]], r["array"])
        lines.append((prefix + ("└─ " if last else "├─ ") if depth else "") + line)
        tree.append({"what": name, "job_id": r["job_id"], "dependency": dep, "tasks": st[r["job_id"]]["tasks"],
                     "reasons": dict(st[r["job_id"]]["reasons"]), "commit": r.get("commit", "")[:12]})
        ch = kids.get(r["job_id"], [])
        for i, k in enumerate(ch):
            show(k, prefix + ("   " if last else "│  ") if depth else "", i == len(ch) - 1, depth + 1)

    for r in roots:
        show(r, "", True, 0)
    for chk in sorted(path.parent.glob("check/*/check_*.json")):
        try:
            c = json.loads(chk.read_text())
        except json.JSONDecodeError:
            continue
        lines.append(f"J1 check of {c.get('set')}: {'PASS' if c.get('pass') else 'FAIL'}"
                     + ("; " + "; ".join(c.get("why", [])[:6]) if c.get("why") else ""))
    print("\n".join(lines))
    if a.json:
        Path(a.json).write_text(json.dumps(tree, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
