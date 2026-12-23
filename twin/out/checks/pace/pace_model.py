#!/usr/bin/env python3
"""Hours a one-year exact-GP twin row takes on ORC with this code, from what was measured on the runner (issue 72).

    python twin/out/checks/pace/pace_model.py        # prints the table, writes pace_1y.json and pace.png

Inputs, all in this folder (README.md says how each was made):
- data/inflight_sobol_1y.json: at every ask of a one-year campaign, the runs the policy counts as in flight
  (``inflight()``): [day, asked, in flight, given];
- data/cost_ucb_new.json, data/cost_qnipv_new.json: one decision's CPU seconds, by part, at 400 results (the GP's
  conditioning set full, about 3,900 readings) with m runs in flight;
- data/{old,new}_qnipv_s0_128d.calls.jsonl, data/{old,new}_ucb_s0_102.6d.calls.jsonl: every decision of a real row
  before and after the memory fix, on one CPU.

The model: a costly decision a simulated day (DECISIONS_A_DAY, from the qNIPV row's days 110 to 128); each costs the
steady part of the scan's decision at that day's pending stripes (3 per run in flight) plus the fit's share
(FIT_SHARE: the share of costly decisions that refit, from the same days); the scan's cost is interpolated in the
pending stripes on a power law fitted through its points. UCB's first days, below 512 tested stripes, take the direct
path (every candidate batch scored with the pending points on the GP); they are taken from the real rows. Runner
CPU-seconds become ORC m12 hours with twin/orc/BRIEF.md's factor (1.73).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
ORC_FACTOR = 1.73           # an m12 core takes 1.73 times the runner's time (twin/orc/BRIEF.md, 2026-12-18)
DAY_END = 365.25


def load_calls(name):
    p = DATA / f"{name}.calls.jsonl"
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def costly(rows, lo=0.0, hi=1e9):
    return [r for r in rows if lo <= r["day"] < hi and r.get("cpu_s", 0) > 1.0]


def fit_power(P, c):
    """c = c0 + a P^p through the scan's points (c0 at P = 0)."""
    P, c = np.asarray(P, float), np.asarray(c, float)
    c0 = float(c[P == P.min()][0])
    m = (P > P.min()) & (c > c0)
    if m.sum() < 1:
        return c0, 0.0, 1.0
    if m.sum() == 1:
        p = 2.0
        a = (c[m][0] - c0) / P[m][0] ** p
        return c0, float(a), p
    p, la = np.polyfit(np.log(P[m]), np.log(c[m] - c0), 1)
    return c0, float(np.exp(la)), float(p)


def main() -> int:
    out = {}
    # ---- runs counted in flight against the simulated day
    inf = np.array(json.loads((DATA / "inflight_sobol_1y.json").read_text()), float)
    day, nin = inf[:, 0], inf[:, 2]
    m = day >= 95
    slope, icept = np.polyfit(day[m], nin[m], 1)
    out["inflight"] = dict(per_day=round(float(slope), 2), at_day_120=round(float(icept + slope * 120)),
                           at_day_200=round(float(icept + slope * 200)), at_day_365=round(float(icept + slope * 365)))

    def runs_in_flight(d):
        return np.maximum(0.0, icept + slope * d)

    # ---- the real qNIPV row: decisions a day and the share that refit, days 110 to 128 (new code)
    q_new = load_calls("new_qnipv_s0_128d")
    late = costly(q_new, 110, 128.01)
    per_day = len(late) / (128.0 - 110.0)
    fit_share = sum(1 for r in late if (r.get("parts") or {}).get("fit", 0) > 1.0) / max(1, len(late))
    out["real_rows"] = dict(decisions_a_day=round(per_day, 2), refit_share=round(fit_share, 2))
    for tag in ("old", "new"):
        rows = load_calls(f"{tag}_qnipv_s0_128d")
        if rows:
            out["real_rows"][f"qnipv_{tag}_cpu_s_to_day_128"] = round(sum(r["cpu_s"] for r in rows), 1)
    # ---- the scans: steady cost (the decision less its fit) against pending stripes
    model = {}
    for arm in ("ucb", "qnipv"):
        p = DATA / f"cost_{arm}_new.json"
        if not p.exists():
            continue
        pts = json.loads(p.read_text())
        P = np.array([3 * r["m"] for r in pts], float)
        steady = np.array([r["cpu_s"] - r["parts"].get("fit", 0.0) for r in pts], float)
        fit = float(np.mean([r["parts"].get("fit", 0.0) for r in pts]))
        c0, a, pw = fit_power(P, steady)
        rss = np.array([r["maxrss_mb"] for r in pts], float)
        q = np.polyfit(P, rss, 2) if len(P) >= 3 else np.array([0.0, 0.0, rss[0]])   # memory grows as P squared
        model[arm + "_mem"] = [float(v) for v in q]
        model[arm] = dict(points=[dict(m=r["m"], pending_stripes=3 * r["m"], cpu_s=r["cpu_s"],
                                       steady_cpu_s=round(r["cpu_s"] - r["parts"].get("fit", 0.0), 2),
                                       parts=r["parts"], maxrss_mb=r["maxrss_mb"]) for r in pts],
                          steady_fit=dict(c0=round(c0, 2), a=a, power=round(pw, 3)), fit_cpu_s=round(fit, 1))
    mem_fits = {a[:-4]: model.pop(a) for a in list(model) if a.endswith("_mem")}
    out["scan"] = model

    def decision_cost(arm, P):
        f = model[arm]["steady_fit"]
        return f["c0"] + f["a"] * np.power(P, f["power"]) + fit_share * model[arm]["fit_cpu_s"]

    # ---- one year: a costly decision every 1 / per_day days
    est = {}
    for arm, start in (("qnipv", 101.5), ("ucb", 104.2)):
        if arm not in model:
            continue
        days = np.arange(start, DAY_END, 1.0 / per_day)
        P_now = 3.0 * runs_in_flight(days)
        c = decision_cost(arm, P_now)
        early = 0.0
        if arm == "ucb":
            # days 101.5 to 104.2 on the direct path: the real rows' decisions to day 102.6, then the rest of the direct
            # path from ORC's 2026-12-18 calibration row (its first three decisions cost 1.76 times the new code's here)
            u_new = costly(load_calls("new_ucb_s0_102.6d"))
            early = sum(r["cpu_s"] for r in u_new)
            early_orc_calib = 27244.3                      # ORC CPU-s, days 101 to 104.2 (pace_1y.py, 2026-12-23)
            ratio = early / 2796.0 if u_new else 1.0       # its first three decisions: 313 + 905 + 1578 CPU-s
            early = early_orc_calib * ratio / ORC_FACTOR if u_new else early_orc_calib / ORC_FACTOR
        tot = early + float(c.sum())
        by = {}
        for d in (120, 150, 200, 250, 300, 365):
            mm = days < d
            by[str(d)] = round((early + float(c[mm].sum())) * ORC_FACTOR / 3600.0, 1)
        # if inflight() cleared landed runs: about 16 runs (a day's plan) in flight at most
        c_fixed = decision_cost(arm, np.full_like(days, 3.0 * 16))
        # the first decision longer than a 72 h job can hold (70 h usable): past it no job ends a decision, so the
        # chain stops there (no checkpoint can be written inside a decision)
        stall = days[c * ORC_FACTOR > 70.0 * 3600.0]
        est[arm] = dict(decisions=int(len(days)), runner_cpu_h=round(tot / 3600.0, 1),
                        stalls_on_m12_at_day=round(float(stall[0]), 1) if len(stall) else None,
                        m12_hours_to_stall=round((early + float(c[days < stall[0]].sum())) * ORC_FACTOR / 3600.0, 1)
                        if len(stall) else None,
                        m12_hours=round(tot * ORC_FACTOR / 3600.0, 1), m12_hours_by_day=by,
                        last_decision_m12_s=round(float(c[-1]) * ORC_FACTOR),
                        peak_gb_at_day={str(dd): round(float(np.polyval(mem_fits[arm], 3.0 * runs_in_flight(dd))) / 1024.0,
                                                       1) for dd in (120, 200, 365)},
                        jobs_of_72h=int(np.ceil(tot * ORC_FACTOR / 3600.0 / 70.0)),
                        if_inflight_cleared_m12_hours=round((float(c_fixed.sum()) + (0 if arm != "ucb" else 0.0))
                                                            * ORC_FACTOR / 3600.0, 1))
    out["one_year"] = est
    (HERE / "pace_1y.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    try:
        figure(out, inf)
    except ImportError as e:
        print(f"no figure: {e}")
    return 0


def figure(out, inf):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
    a1.plot(inf[:, 0], inf[:, 2], color="#444444", lw=1.2)
    a1.set_xlabel("simulated day")
    a1.set_ylabel("runs the policy counts as in flight")
    a1.set_xlim(90, 366)
    a1.text(250, out["inflight"]["at_day_200"] * 0.55, f"+{out['inflight']['per_day']:.0f} a day: landed runs\nare "
            "never cleared", color="#444444")
    colors = {"ucb": "#b2182b", "qnipv": "#2166ac"}
    names = {"ucb": "UCB (table path)", "qnipv": "qNIPV"}
    for arm, mdl in out["scan"].items():
        P = np.array([p["pending_stripes"] for p in mdl["points"]], float)
        c = np.array([p["steady_cpu_s"] for p in mdl["points"]], float)
        a2.plot(P, c, "o", color=colors[arm])
        f = mdl["steady_fit"]
        xx = np.linspace(0, max(P.max(), 1), 100)
        a2.plot(xx, f["c0"] + f["a"] * xx ** f["power"], color=colors[arm], lw=1)
        a2.text(P.max(), c.max(), f"  {names[arm]}", color=colors[arm], va="center")
    a2.set_xlabel("pending stripes in a decision (3 a run in flight)")
    a2.set_ylabel("CPU-s a decision, runner, no refit")
    fig.suptitle("Exact-GP decisions slow down as runs that already landed stay pending", fontsize=13)
    fig.tight_layout()
    fig.savefig(HERE / "pace.png", dpi=130)
    print("pace.png written")


if __name__ == "__main__":
    raise SystemExit(main())
