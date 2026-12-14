"""ORC's factor, an ORC core's time over the runner's, from what an ORC session measured. Writes
twin/out/bench/orc_factor.json, which twin/sizing.py reads (``ORC_FACTOR``, and which rows count as made on ORC).

    python twin/orc/factor.py --date 2026-12-14 --thread "issue 72" --run 49308360949

Run it on the runner after ``orc.sh fetch``: it reads what the fetches keep.

* **The GP check** at the start of every ORC job (``python -m twin.gpcheck``: three campaign rows, 33 BoTorch fits),
  from the job logs each fetch keeps in twin/out/bench/orc/<plan>/<stamp>/, against the same check on the runner
  (twin/out/checks/gpcheck_runner.json). A job whose check stopped it still measured its seconds.
* **Twin rows of the same arm and seed** made on both: the simulation's cumulative CPU seconds at the same simulated
  day (the last plan of the shorter row, from each row's record of its plans), ORC's over the runner's. Cross-CPU,
  the two rows' decisions drift apart after the first fits (twin/out/checks/cross_cpu/README.md), so the results
  each had by that day are recorded beside the ratio.

The factor is the largest ratio (the safe side). ORC's nodes are told apart from the runner's by CPU model and glibc
together (one GitHub runner type also has an AMD EPYC 7763, with Ubuntu's glibc).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from twin import bench as B  # noqa: E402

ORC_GLIBC = "glibc-2.34"                         # ORC's RHEL 9 nodes (2026-12-14)


MIN_CPUS = 3  # the GP check's seconds are the wall time of three campaign rows run at once (one a CPU)


def _log_checks() -> list:
    """(job id, plan, seconds, CPU) of every GP check in the fetched job logs, one per job. Jobs with fewer than
    MIN_CPUS CPUs are left out: their three check rows can't run at once, so the check takes longer for that reason
    alone (orc-calib-gp2's 2-CPU job took 145.5 s against 83 to 95 s with 4)."""
    out = {}
    for p in sorted((B.OUT / "orc").glob("*/*/cnt-twin-*.out")):
        m = re.search(r"_(\d+)_(\d+)\.out$", p.name)
        job = m.group(1) if m else p.stem
        text = p.read_text(errors="replace")
        c = re.search(r"(\d+) CPUs, --hours", text)
        if c and int(c.group(1)) < MIN_CPUS:
            continue
        for line in text.splitlines():
            line = line.strip()
            if line.startswith('{"match"'):
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if d.get("secs"):
                    out[job] = dict(job=job, plan=p.parent.parent.name, secs=float(d["secs"]), cpu=d.get("cpu"))
    return [out[k] for k in sorted(out)]


def _cpu_at(r: dict, day: float) -> tuple:
    """(simulation CPU s, results) of a twin row at its last plan on or before ``day``."""
    best = (0.0, 0)
    for d in (r.get("timing") or {}).get("decisions") or []:
        if d[0] <= day + 1e-9:
            best = (float(d[3]), int(d[1]))
    return best


def _row_pairs(orc_cpu: str) -> list:
    rows = B.rows()
    on_orc = [r for r in rows.values() if (r.get("env") or {}).get("cpu") == orc_cpu
              and (r.get("env") or {}).get("glibc") == ORC_GLIBC and r["cfg"]["engine"] == "twin"]
    out = []
    for o in on_orc:
        for h in rows.values():
            e = h.get("env") or {}
            if (h["cfg"]["engine"] != "twin" or h["cfg"]["arm"] != o["cfg"]["arm"] or h["cfg"]["seed"] != o["cfg"]["seed"]
                    or e.get("glibc") == ORC_GLIBC or not (h.get("timing") or {}).get("decisions")):
                continue
            day = min(o["timing"]["decisions"][-1][0], h["timing"]["decisions"][-1][0])
            oc, on = _cpu_at(o, day)
            hc, hn = _cpu_at(h, day)
            if hc < 10.0:                            # too short to time (a model-free row)
                continue
            if not on or not hn or oc <= 0.0:        # no plan by that day in one row's record (a decade row's
                continue                             # decisions are thinned to 400), so nothing to compare
            out.append(dict(kind="row", arm=o["cfg"]["arm"], seed=o["cfg"]["seed"], day=round(day, 1),
                            orc_row=o["run_id"], runner_row=h["run_id"], runner_cpu=e.get("cpu"),
                            orc_cpu_s=round(oc, 1), runner_cpu_s=round(hc, 1), orc_results=on, runner_results=hn,
                            ratio=round(oc / hc, 3)))
    return out


def main(argv) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--thread", default="")
    ap.add_argument("--run", default="")
    ap.add_argument("--where", default="m12 (zen3)")
    a = ap.parse_args(argv)
    ref = json.loads((ROOT / "twin/out/checks/gpcheck_runner.json").read_text())
    ref_s = float(ref["secs"])
    ref_cpu = (json.loads((ROOT / "twin/out/checks/gpcheck.json").read_text()).get("env") or {}).get("cpu")
    checks = _log_checks()
    if not checks:
        print("no GP check in twin/out/bench/orc/*/*/cnt-twin-*.out: fetch a plan first")
        return 1
    cpus = sorted({c["cpu"] for c in checks if c["cpu"]})
    if len(cpus) != 1:
        print(f"GP checks on {len(cpus)} CPU models ({cpus}): one factor a model is not written yet")
        return 1
    measured = [dict(kind="gpcheck", job=c["job"], plan=c["plan"], orc_s=c["secs"], runner_s=ref_s,
                     ratio=round(c["secs"] / ref_s, 3)) for c in checks]
    measured += _row_pairs(cpus[0])
    f = max(m["ratio"] for m in measured)
    out = dict(factor=round(f, 2), rule="the largest measured ratio (the safe side)",
               machines=[dict(cpu=cpus[0], glibc=ORC_GLIBC, where=a.where)],
               runner=dict(cpu=ref_cpu, gpcheck_s=ref_s),
               session=dict(date=a.date, thread=a.thread, run=a.run), measured=measured)
    p = B.OUT / "orc_factor.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    for m in measured:
        print(json.dumps(m))
    print(f"wrote {p.relative_to(ROOT)}: factor {out['factor']} ({len(measured)} measurements)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
