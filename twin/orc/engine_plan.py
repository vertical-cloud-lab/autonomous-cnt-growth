#!/usr/bin/env python3
"""Cut the ORC plan for what the campaign engine's search fix left undone on the runner (issue 72, 2026-12-25,
second run). Nothing is submitted.

    python twin/orc/engine_plan.py [--name engine-search]

Two parts, both with the new search (simulation/campaign/engine.py ``search_batch``):

1. Child 6's stand-in BO arms to their report horizons (twin/report/standin.py): the cell (``auto``) to ten years
   and the furnace with the optimizer (``conv_bo``) to five, 16 seeds each, plus the old list (``~list``) on the
   same seeds and machine as the control. The runner redid them to one year (``auto``) and two (``conv_bo``) only.
   Run as a Slurm array (twin/orc/standin_engine.sbatch), one row a task: ``<name>-standin.json``.
2. The engine's own BO arms (``c70``) with the new search: ``engine_opt_1y`` (12 seeds, a year: the log-EI year the
   narrated videos quote) and ``engine_opt_10y`` (16 seeds, ten years), as a bench plan for twin/orc/orc.sh:
   ``<name>-c70.json``, rows packed into jobs of WORKERS processes by longest-first.

Estimates are m12 hours, ORC's factor 1.73 on this runner's seconds (twin/orc/fix_plan.py), from: the old rows'
measured seconds without their acquisition (child 6's committed stand-in rows; the bench's c70 rows) plus the picks a
row makes (the engine's schedule) times the new search's wall seconds a pick, measured on the runner's stand-in rows
by acquisition kind (twin/out/checks/engine_search/pick_cost.json, four rows at once on four vCPUs, so on the high
side). Where a kind or batch size was not measured the nearest measured one is used and the job says so. Cut it once
the code is committed: a job refuses another code tree.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from twin import bench as B  # noqa: E402
from twin import repro as R  # noqa: E402

ORC_FACTOR = 1.73
WORKERS = 4                       # c70 rows a job, one core each
JOB_WALL_H = 10.0                 # m12 hours of wall a c70 job is packed to (TIME=24:00:00 leaves room)
STANDIN_ROWS = ROOT / "twin" / "report" / "out" / "standin" / "rows"
PICK_COST = ROOT / "twin" / "out" / "checks" / "engine_search" / "pick_cost.json"
STANDIN_PLAN = [  # (arm, years): the new search and its control, 16 seeds each
    ("auto", 10.0), ("auto~list", 10.0), ("conv_bo", 5.0), ("conv_bo~list", 5.0)]
SWITCH_RUNS_CELL = 1950           # the cell's runs at the qNIPV -> EI switch (day 129 of operation), from the logs
LARGE_LIST = 1.1                  # a qNIPV pick from 1,024 candidates against the measured 512 (the list's scores)



def _and(xs):
    """'a', 'a and b', 'a, b and c'."""
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]

def schedule_picks(n_runs: float, switch_runs: float | None = None) -> dict:
    """Picks a row makes by its runs (simulation/campaign/engine.py ``schedule``), split at ``switch_runs`` (qNIPV
    before, EI after; None: one kind), by batch size."""
    out = defaultdict(float)
    n = 0.0
    while n < n_runs - 1e-9:
        if n < 560:
            B_, rep, lim = 7, 1, 560
        elif n < 2000:
            B_, rep, lim = 16, 1, 2000
        elif n < 11708:
            B_, rep, lim = 112, 1, 11708
        else:
            B_, rep, lim = 224, 4, math.inf
        step = min(lim, n_runs) - n
        kind = "qnipv" if switch_runs is None or n < switch_runs else "ei"
        if switch_runs is not None and n < switch_runs < n + step:
            step = switch_runs - n
        out[(kind, B_ // rep)] += step / rep
        n += step
    return dict(out)


def per_pick(cost: dict, kind: str, b: int) -> tuple:
    """Wall seconds a pick (runner) for an acquisition kind and batch size, and how it was found."""
    a = cost.get(f"{kind}_B{b}")
    if a and a.get("wall_s_per_pick_median"):
        return a["wall_s_per_pick_median"], f"{kind} B{b} measured"
    # nearest measured batch size, same list size first (512 candidates under 50 picks, 1,024 from 50)
    same = sorted(((int(k.split("_B")[1]), v) for k, v in cost.items() if k.startswith(f"{kind}_B")
                   and v.get("wall_s_per_pick_median")), key=lambda t: ((t[0] >= 50) != (b >= 50), abs(t[0] - b)))
    if same:
        bb, v = same[0]
        f = LARGE_LIST if (kind == "qnipv" and b >= 50 > bb) else 1.0
        return v["wall_s_per_pick_median"] * f, f"{kind} B{b} from B{bb}" + (f" x {f}" if f != 1.0 else "")
    raise KeyError(f"no measured pick cost for {kind}")


def standin_base(arm: str, years: float) -> tuple:
    """(seconds of an old row without its acquisition, runs) from child 6's committed rows (arm at its horizon)."""
    rs = [json.loads(p.read_text()) for p in sorted(STANDIN_ROWS.glob(f"{arm}_y*_s*.json"))]
    rs = [r for r in rs if abs(r["years"] - years) < 1e-6] or rs
    base = st.mean(r["timing"]["total_s"] - r["timing"]["acquisition_s"] for r in rs)
    runs = st.mean(r["n_runs"] for r in rs)
    old_acq = st.mean(r["timing"]["acquisition_s"] for r in rs)
    return base, runs, old_acq, len(rs)


def c70_base() -> dict:
    """(arm, years) -> mean seconds of the bench's old c70 rows without their acquisition, and their acquisition."""
    out = defaultdict(list)
    for r in B.rows().values():
        c = r["cfg"]
        if c["engine"] == "campaign70" and "~" not in c["arm"]:
            t = r["timing"]
            out[(c["arm"], round(c["years"], 6))].append((t["total_s"] - t.get("acquisition_s", 0.0),
                                                          t.get("acquisition_s", 0.0)))
    return {k: (st.mean(x[0] for x in v), st.mean(x[1] for x in v), len(v)) for k, v in out.items()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default="engine-search")
    a = ap.parse_args(argv)
    pc = json.loads(PICK_COST.read_text())
    cell, furn = pc["arms"]["auto"], pc["arms"].get("conv_bo", {})
    made = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tree, commit = R.code_tree(), R.code()["commit"]

    # ---- part 1: the stand-in rows, one a task
    tasks = []
    for arm, years in STANDIN_PLAN:
        base_arm, _, tag = arm.partition("~")
        base, runs, old_acq, n_old = standin_base(base_arm, 10.0 if base_arm == "auto" else 5.0)
        frac = years / (10.0 if base_arm == "auto" else 5.0)
        if tag == "list":
            sec, basis = (base + old_acq) * frac, f"child 6's committed rows ({n_old}): {base + old_acq:.0f} s"
        elif base_arm == "auto":
            picks = schedule_picks(runs * frac, SWITCH_RUNS_CELL)
            parts, sec = [], base * frac
            for (kind, b), n in sorted(picks.items()):
                w, how = per_pick(cell, kind, b)
                sec += n * w
                parts.append(f"{n:,.0f} {kind} picks of B{b} at {w:.3f} s ({how})")
            basis = f"old row without acquisition {base * frac:.0f} s + " + "; ".join(parts)
        else:   # the furnace: 10 picks a decision, one stripe; qNIPV to day 129, then EI
            picks_total = runs * frac
            q = min(picks_total, runs * 129.0 / (5.0 * 365.25))     # qNIPV for the first 129 of the row's days
            src = furn if furn else cell
            wq, hq = per_pick(src, "qnipv", 10) if furn else (cell["qnipv_B16"]["wall_s_per_pick_median"], "cell B16")
            we, he = per_pick(src, "ei", 10) if furn else (cell["ei_B16"]["wall_s_per_pick_median"], "cell B16")
            sec = base * frac + q * wq + (picks_total - q) * we
            basis = (f"old row without acquisition {base * frac:.0f} s + {q:,.0f} qNIPV picks at {wq:.3f} s ({hq}) + "
                     f"{picks_total - q:,.0f} EI picks at {we:.3f} s ({he})")
        h = sec * ORC_FACTOR / 3600.0
        for s in range(16):
            tasks.append(dict(task=len(tasks), arm=arm, seed=s, years=years, est_m12_h=round(h, 2), basis=basis))
    sp = dict(name=f"{a.name}-standin", made_utc=made, code_tree=tree, commit=commit,
              script="twin/orc/standin_engine.sbatch", rows_out="twin/report/out_engine_fix/rows_orc",
              est=dict(m12_hours=round(sum(t["est_m12_h"] for t in tasks), 1), orc_factor=ORC_FACTOR,
                       longest_row_m12_h=max(t["est_m12_h"] for t in tasks)),
              tasks=tasks)

    # ---- part 2: the c70 rows, a bench plan
    base = c70_base()
    est = []
    notes = {}
    done = {}                         # rows the runner already made with the new search (same code, same seeds)
    for f in sorted(B.RUNS.glob("engine_opt_*.slice-runner-*.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done[r.get("run_id")] = r
    skipped, calib = [], []
    for name in ("engine_opt_1y", "engine_opt_10y"):
        for c in B.cfgs_of(name):
            pol, _ = B.c70_arm(c["arm"])
            y = round(c["years"], 6)
            b0 = base.get((pol, y)) or base.get((pol, 10.0)) or base.get((pol, 1.0))
            bsec = b0[0] if (pol, y) in base else b0[0] * y / (10.0 if (pol, 10.0) in base else 1.0)
            sw = {"qnipv": None, "qnipv_cost": None, "ucb": 0.0, "ei": 0.0, "hybrid": B_HYBRID}[pol]
            picks = schedule_picks(B.YEAR_RUNS * c["years"], sw)
            sec, parts = bsec, []
            for (kind, b), n in sorted(picks.items()):
                k2 = "ei" if kind == "ei" else "qnipv"
                w, how = per_pick(cell, k2, b)
                sec += n * w
                parts.append(f"{n:,.0f} {kind if pol != 'ucb' else 'UCB (as EI)'} picks of B{b} ({how})")
            if B.run_id(c) in done:       # made on the runner: left out, and its measured time calibrates the rest
                skipped.append(B.run_id(c))
                meas = (done[B.run_id(c)].get("timing") or {}).get("total_s")
                if meas:
                    calib.append(dict(run_id=B.run_id(c), measured_s=round(float(meas), 1), estimated_s=round(sec, 1)))
                continue
            est.append((B.run_id(c), sec * ORC_FACTOR))
            notes[(pol, y)] = f"old rows without acquisition {bsec:.0f} s + " + "; ".join(parts)
    # The stand-ins' per-pick seconds undercount the engine's own rows (log EI from day 0 makes dearer picks, and
    # every decision is logged): scale the c70 estimates by the measured over the estimated seconds of the rows the
    # runner made, when that is above 1. Measured on log EI only, so the other arms' scale is an assumption.
    ratio = st.median(x["measured_s"] / x["estimated_s"] for x in calib) if calib else 1.0
    scale = max(1.0, ratio)
    est = [(r, s * scale) for r, s in est]
    total = sum(s for _, s in est)
    jobs_n = max(1, math.ceil(total / (WORKERS * JOB_WALL_H * 3600.0 * 0.85)))
    bins = B._lpt(est, jobs_n)
    d = dict(est)
    cp = dict(name=f"{a.name}-c70", experiments=["engine_opt_1y", "engine_opt_10y"], n_runs=len(est),
              est_core_h=round(total / 3600.0, 2), workers=WORKERS, hours=JOB_WALL_H, code_tree=tree, commit=commit,
              made_utc=made, too_long=[], done_on_runner=skipped,
              est=dict(basis="m12 hours at ORC's factor 1.73 on the runner's loaded seconds (pick_cost.json), times "
                             "the calibration; see notes", orc_factor=ORC_FACTOR,
                       calibration=dict(scale=round(scale, 3), rows=calib,
                                        note="median of measured over estimated runner seconds of the c70 rows made "
                                             "on the runner (log EI only); applied to every c70 row when above 1"),
                       notes={f"{p} {y:g}y": v for (p, y), v in sorted(notes.items())}),
              jobs=[dict(job=i, est_core_h=round(b_[0] / 3600.0, 2), est_wall_h=round(b_[0] / 3600.0 / WORKERS, 2),
                         max_row_h=round(max([d[r] for r in b_[1]] + [0.0]) / 3600.0, 3), runs=b_[1])
                    for i, b_ in enumerate(bins)])
    B.PLANS.mkdir(parents=True, exist_ok=True)
    (B.PLANS / f"{a.name}-standin.json").write_text(json.dumps(sp, indent=1) + "\n")
    (B.PLANS / f"{a.name}-c70.json").write_text(json.dumps(cp, indent=1) + "\n")
    (HERE / "ENGINE_PLAN.md").write_text(markdown(a.name, sp, cp))
    print(f"stand-in: {len(tasks)} rows, {sp['est']['m12_hours']} m12 h; c70: {len(est)} rows in {len(bins)} jobs, "
          f"{cp['est_core_h']} m12 h -> twin/out/bench/plans/{a.name}-*.json, twin/orc/ENGINE_PLAN.md")
    return 0


B_HYBRID = 2000.0                 # simulation/campaign/engine.py HYBRID_SWITCH_RUNS


def markdown(name: str, sp: dict, cp: dict) -> str:
    by = defaultdict(lambda: [0, 0.0, 0.0])
    for t in sp["tasks"]:
        v = by[(t["arm"], t["years"])]
        v[0] += 1
        v[1] += t["est_m12_h"]
        v[2] = t["est_m12_h"]
    c70 = defaultdict(lambda: [0, 0.0])
    est = {}
    for j in cp["jobs"]:
        for r in j["runs"]:
            est[r] = None
    L = ["<!-- Written by twin/orc/engine_plan.py with its two plan files; rerun it rather than editing. -->",
         "# The ORC plan for the campaign engine's search fix (issue 72, 2026-12-25; not submitted)", "",
         f"Plan files: [`{sp['name']}.json`](../out/bench/plans/{sp['name']}.json) (child 6's stand-in rows, a Slurm "
         f"array) and [`{cp['name']}.json`](../out/bench/plans/{cp['name']}.json) (the engine's own BO arms, a bench "
         f"plan for `orc.sh`), cut at commit `{sp['commit'][:7]}` (code tree `{sp['code_tree']}`). Nothing here was "
         "submitted. It is separate from [`FIX_PLAN.md`](FIX_PLAN.md), which is pinned to its own commit and is not "
         "changed by this plan.", "",
         "Both parts use the new search: each pick of the greedy batch optimized over the continuous recipe space "
         "(simulation/campaign/engine.py `search_batch`). The runner redid the stand-ins' BO arms on 16 seeds to one "
         "year (the cell) and two (the furnace with the optimizer); see "
         "[`twin/report/out_engine_fix/`](../report/out_engine_fix/tables.md). What follows is what did not fit.", "",
         "| Part | What | Rows | Estimated m12 core-hours | Longest row (m12 h) |", "|---|---|---|---|---|"]
    for (arm, years), v in sorted(by.items()):
        what = {"auto": "the cell, new search", "auto~list": "the cell, old list (control, same machine)",
                "conv_bo": "the furnace with the optimizer, new search",
                "conv_bo~list": "the furnace with the optimizer, old list (control)"}[arm]
        L.append(f"| stand-in | {what}, {years:g} years, seeds 0 to 15 | {v[0]} | {v[1]:,.1f} | {v[2]:.2f} |")
    n1 = sum(1 for j in cp["jobs"] for r in j["runs"] if r.endswith("_1y"))
    n10 = sum(1 for j in cp["jobs"] for r in j["runs"] if r.endswith("_10y"))
    L.append(f"| c70 | `engine_opt_1y`: qNIPV, qNIPV per cell minute, UCB, log EI, hybrid; seeds 0 to 11, a year | "
             f"{n1} | | |")
    L.append(f"| c70 | `engine_opt_10y`: the same five arms, seeds 0 to 15, ten years | {n10} | "
             f"{cp['est_core_h']:,.1f} (both c70 rows) | {max(j['max_row_h'] for j in cp['jobs']):.2f} |")
    if cp.get("done_on_runner"):
        L += ["", f"Left out of the c70 plan: {len(cp['done_on_runner'])} rows the runner already made with the new "
                  "search and the same code (`" + "`, `".join(cp["done_on_runner"][:3]) +
                  ("`, ..." if len(cp["done_on_runner"]) > 3 else "`") + "; `twin/out/bench/runs/engine_opt_1y."
                  "slice-runner-*.jsonl`)."]
    cal = cp["est"].get("calibration") or {}
    if cal.get("rows"):
        L += ["", "Those rows also calibrate the c70 estimates: they took " +
                  _and([f"{x['measured_s']:,.0f} s" for x in cal["rows"]]) + " on the runner against " +
                  _and([f"{x['estimated_s']:,.0f} s" for x in cal["rows"]]) + " estimated from the stand-ins' "
                  f"picks (log EI from day 0 makes dearer picks, and every decision is logged), so every c70 row is "
                  f"costed at {cal['scale']:.2f} times its pick-based estimate. That scale was measured on log EI "
                  "only; the other arms may differ."]
    longest = max(j["max_row_h"] for j in cp["jobs"])
    if longest > 18.0:
        L += ["", f"**Before submitting:** the longest c70 rows (ten years) are estimated at {longest:.0f} m12 hours "
                  "each, close to the `TIME=24:00:00` in the command below. Give those jobs more time, or run the "
                  "ten-year rows as their own jobs with a longer limit, so none is cut off."]
    L += ["", f"Total: {sp['est']['m12_hours'] + cp['est_core_h']:,.0f} m12 core-hours "
              f"({sp['est']['m12_hours']:,.0f} stand-in, {cp['est_core_h']:,.0f} c70). The c70 rows are packed into "
              f"{len(cp['jobs'])} jobs of {cp['workers']} rows at a time, about {JOB_WALL_H:g} h of wall each by "
              "estimate.", "",
          "**How the estimates were made** (m12 hours, ORC's factor 1.73 on this runner's seconds): an old row's "
          "measured seconds without its acquisition, plus the picks a row makes (the engine's schedule: 7 a decision "
          "to 560 runs, 16 to 2,000, 112 to 11,708, then 56 designs grown 4 times) times the new search's seconds a "
          "pick, measured by acquisition kind on the runner's stand-in rows "
          "([`pick_cost.json`](../out/checks/engine_search/pick_cost.json)). Those were measured with four rows at "
          "once on the runner's four vCPUs, so they are on the high side. UCB was not measured; it is costed as log "
          "EI. qNIPV picks from 1,024 candidates are costed at 1.1 times the measured 512-candidate picks.", ""]
    for k, v in cp["est"]["notes"].items():
        L.append(f"- c70 {k}: {v}.")
    seen = set()
    for t in sp["tasks"]:
        if (t["arm"], t["years"]) not in seen:
            seen.add((t["arm"], t["years"]))
            L.append(f"- stand-in {t['arm']} {t['years']:g}y: {t['basis']}.")
    L += ["", "**Submitting (from an approval-gated ORC session; twin/orc/BRIEF.md's setup first):**", "", "```bash",
          "# 1. the stand-in rows: one Slurm array task a row, one core each, from a worktree at the plan's commit",
          f"sbatch --array=0-{len(sp['tasks']) - 1}%32 --export=ALL,REPO_DIR=\"$PWD\",PLAN=twin/out/bench/plans/"
          f"{sp['name']}.json,OUT_DIR=\"$RUN_FOLDER/standin\" twin/orc/standin_engine.sbatch",
          "# 2. the c70 rows: a bench plan; every decision's log goes to the job folder",
          f"TIME=24:00:00 CPUS={cp['workers']} MEM=16G CONSTRAINT=zen3 CAMPAIGN_DECISION_LOG=declogs \\",
          f"    bash twin/orc/orc.sh submit twin/out/bench/plans/{cp['name']}.json", "```", "",
          "Each stand-in task writes its row, its decision logs (`CAMPAIGN_DECISION_LOG`) and a `PROVENANCE.json` "
          "(job, node, start and end, commit, command, environment lock hash, every output's sha256) under "
          "`OUT_DIR`. Bring the rows back into `twin/report/out_engine_fix/rows_orc/`, run "
          "`python twin/report/search_fix.py` with those rows, and keep the decision logs as CLAUDE.md's ORC data "
          "rules say (bundles with sha256 in a manifest, a public archive or the lab's Box folder). Rows made on "
          "ORC are compared with ORC rows only: the `~list` control runs on the same machine, so old and new are "
          "never mixed across machines in one comparison.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    sys.exit(main())
