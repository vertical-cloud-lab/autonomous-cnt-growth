"""Throughput of the twin's facility cases: forests grown and tested a year, station use, and the bottleneck.

16 seeds per case (the lab's twin standard: at least 12), a 5-year horizon reported at 1, 2 and 5 years, and a
10-year run of the proposed and conventional cases. The policy is the stub (random recipes, indentation on every
forest; in the conventional lab on half of them, child 3's assumption) because throughput depends on the recipes'
growth times and gas use, not on how they are chosen; child 4's policies replace it.

    python -m twin.throughput run [--seeds 16] [--years 5] [--procs 2]
    python -m twin.throughput decade [--seeds 16]
    python -m twin.throughput case --case envelope random 5 --procs 1   # one grid line, in its own rows file
    python -m twin.throughput report        # tables from every saved rows_*.jsonl

Writes twin/out/throughput/rows_grid.jsonl and rows_decade.jsonl (one line per case and seed; a rerun skips rows
already there), summary.json and summary.md. The figures come from twin/figures/make_figures.py.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "throughput"
FIG = HERE / "figures"
GRID = [  # (case, policy, years)
    ("proposed", "random", 5), ("evaporator", "random", 5), ("evaporator_sem", "random_sem", 5),
    ("two_cells", "random", 5), ("two_cells_hotel144", "random", 5), ("hotel24", "random", 5), ("weeknights", "random", 5), ("attended", "random", 5),
    ("conventional", "random_mixed", 5), ("ops_check", "ops_recipe", 1), ("envelope", "random", 5),
]
DECADE = [("proposed", "random", 10), ("conventional", "random_mixed", 10)]


def _one(task):
    case, policy, years, seed = task
    from twin.campaign import run_one
    s, f = run_one(case, policy, seed=seed, years=years)
    keep = ("case", "policy", "years", "seed", "ready_day", "windows", "per_operating_year", "utilization",
            "cell_state_h", "person_h", "person_h_skill", "person_h_per_week", "counts", "faults", "cylinders",
            "bottleneck", "wall_s", "seed_record")
    out = {k: s[k] for k in keep if k in s}
    for w in out.get("windows", {}).values():
        w.pop("counts", None)
    return out


def run(grid, seeds, procs, tag):
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = [(c, p, y if tag != "decade" else y, s) for (c, p, y) in grid for s in range(seeds)]
    path = OUT / f"rows_{tag}.jsonl"
    done = set()
    for p in sorted(OUT.glob("rows_*.jsonl")):          # a row in any rows file counts as done
        for line in p.read_text().splitlines():
            r = json.loads(line)
            done.add((r["case"], r["policy"], r["years"], r["seed"]))
    todo = [t for t in tasks if (t[0], t[1], float(t[2]), t[3]) not in done and (t[0], t[1], t[2], t[3]) not in done]
    t0 = time.time()
    with mp.get_context("fork").Pool(procs) as pool, open(path, "a") as fh:
        for i, r in enumerate(pool.imap_unordered(_one, todo)):
            fh.write(json.dumps(r, default=_json) + "\n")
            fh.flush()
            if (i + 1) % 8 == 0:
                print(f"{i + 1}/{len(todo)} rows, {time.time() - t0:.0f} s", flush=True)
    print(f"{len(todo)} rows in {time.time() - t0:.0f} s -> {path}")


def _json(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return str(o)


def load(tag):
    p = OUT / f"rows_{tag}.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def q(v, p):
    return float(np.percentile(v, p)) if len(v) else float("nan")


def summarize():
    rows = [r for p in sorted(OUT.glob("rows_*.jsonl")) for r in load(p.stem[len("rows_"):])]
    by = {}
    for r in rows:
        by.setdefault((r["case"], r["policy"], int(r["years"])), []).append(r)
    out = {}
    for (case, pol, yrs), rs in sorted(by.items()):
        d = dict(case=case, policy=pol, years=yrs, n_seeds=len(rs))
        for w in ("1y", "2y", "5y", "10y"):
            v = [r["windows"][w]["forests_tested"] for r in rs if w in r.get("windows", {})]
            g = [r["windows"][w]["forests_grown"] for r in rs if w in r.get("windows", {})]
            if v:
                d[f"tested_{w}"] = dict(mean=float(np.mean(v)), p5=q(v, 5), p50=q(v, 50), p95=q(v, 95))
                d[f"grown_{w}"] = dict(mean=float(np.mean(g)))
        py = [r["per_operating_year"]["forests_tested"] for r in rs]
        d["tested_per_operating_year"] = dict(mean=float(np.mean(py)), p5=q(py, 5), p95=q(py, 95))
        d["grown_per_operating_year"] = float(np.mean([r["per_operating_year"]["forests_grown"] for r in rs]))
        st = sorted({k for r in rs for k in r["utilization"]})
        d["utilization"] = {k: float(np.mean([r["utilization"].get(k, 0.0) for r in rs])) for k in st}
        cs = sorted({k for r in rs for k in r["cell_state_h"]})
        span = float(np.mean([r["years"] for r in rs]))
        d["cell_state_h_per_year"] = {k: float(np.mean([r["cell_state_h"].get(k, 0.0) for r in rs])) / span
                                      for k in cs}
        d["person_h_per_week"] = float(np.mean([r["person_h_per_week"] for r in rs]))
        ps = sorted({k for r in rs for k in r["person_h"]})
        d["person_h_per_year"] = {k: float(np.mean([r["person_h"].get(k, 0.0) for r in rs])) / span for k in ps}
        d["cylinders_per_year"] = {k: float(np.mean([r["cylinders"].get(k, 0.0) for r in rs])) / span
                                   for k in sorted({k for r in rs for k in r["cylinders"]})}
        b = [r["bottleneck"]["busiest_station"] for r in rs]
        lost = [r["bottleneck"]["cell_lost_most_to"] for r in rs]
        d["busiest_station"] = max(set(b), key=b.count)
        d["cell_lost_most_to"] = max(set(lost), key=lost.count)
        d["ready_day"] = dict(mean=float(np.mean([r["ready_day"] for r in rs])),
                              min=float(min(r["ready_day"] for r in rs)), max=float(max(r["ready_day"] for r in rs)))
        d["wall_s_mean"] = float(np.mean([r["wall_s"] for r in rs]))
        out[f"{case}/{pol}/{yrs}y"] = d
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    return out


NAMES = {
    "proposed": "Proposed: 1 cell, 72-pocket hotel, cleanroom coupons, metrology, indenter",
    "evaporator": "Proposed with the in-cell evaporator",
    "evaporator_sem": "Evaporator, benchtop SEM on every forest",
    "two_cells": "Two growth cells, evaporator, 72-pocket hotel",
    "two_cells_hotel144": "Two growth cells, evaporator, 144-pocket hotel",
    "hotel24": "24-pocket hotel as drawn",
    "weeknights": "Unattended on weeknights only",
    "attended": "Runs only in staffed hours",
    "conventional": "Conventional lab (hot-wall furnace by hand, half the forests indented on a shared indenter)",
    "ops_check": "Operations model's case (ops recipe, ready on day 0)",
    "envelope": "Proposed, 70 % of requests outside the approved envelope (sign-off at 8:30)",
}


def table_md(s: dict) -> str:
    """The summary as markdown: tested forests per operating year, cumulative at 1, 2 and 5 years (and 10), the
    busiest station and what the cell lost the most time to."""
    def f(d, k):
        v = d.get(k)
        return f"{v['mean']:,.0f}" if v else "-"
    lines = ["| Case | Seeds | Tested a year (mean, P5 to P95) | Grown a year | Tested by year 1 | by year 2 | "
             "by year 5 | by year 10 | Busiest station | Cell lost most to | Person-h a week |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, d in sorted(s.items(), key=lambda kv: -kv[1]["tested_per_operating_year"]["mean"]):
        t = d["tested_per_operating_year"]
        u = d["utilization"].get(d["busiest_station"], 0.0)
        lines.append(f"| {NAMES.get(d['case'], d['case'])} ({d['years']} y) | {d['n_seeds']} | {t['mean']:,.0f} "
                     f"({t['p5']:,.0f} to {t['p95']:,.0f}) | {d['grown_per_operating_year']:,.0f} | "
                     f"{f(d, 'tested_1y')} | {f(d, 'tested_2y')} | {f(d, 'tested_5y')} | {f(d, 'tested_10y')} | "
                     f"{d['busiest_station']} ({u * 100:.0f} %) | {d['cell_lost_most_to']} | "
                     f"{d['person_h_per_week']:.1f} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["run", "decade", "report", "case"])
    ap.add_argument("--case", nargs=3, metavar=("CASE", "POLICY", "YEARS"), help="with 'case': one grid line, "
                    "written to rows_<CASE>.jsonl so it can run beside the grid")
    ap.add_argument("--seeds", type=int, default=16)
    ap.add_argument("--procs", type=int, default=max(1, min(4, os.cpu_count() or 1)))
    a = ap.parse_args()
    if a.what == "run":
        run(GRID, a.seeds, a.procs, "grid")
    elif a.what == "decade":
        run(DECADE, a.seeds, a.procs, "decade")
    elif a.what == "case":
        c, pol, yrs = a.case
        run([(c, pol, int(yrs))], a.seeds, a.procs, c)
    s = summarize()
    (OUT / "summary.md").write_text(
        "# Twin facility throughput (written by `python -m twin.throughput report`)\n\n"
        "Stub policy (random recipes in the full box, indentation on every forest; `random_sem`: the SEM too) and stub "
        "truth. Per operating year: from the ready day (triangular, day 60 to 100) to the horizon. 'Tested by year N' "
        "counts from day 0, so year 1 loses the days before the facility is ready.\n\n" + table_md(s))
    for k, d in s.items():
        t = d.get("tested_1y", {}).get("mean", float("nan"))
        print(f"{k:40s} tested/op-yr {d['tested_per_operating_year']['mean']:7.0f}  year 1 {t:7.0f}  "
              f"busiest {d['busiest_station']} ({d['utilization'].get(d['busiest_station'], 0):.2f})  "
              f"lost to {d['cell_lost_most_to']}")
