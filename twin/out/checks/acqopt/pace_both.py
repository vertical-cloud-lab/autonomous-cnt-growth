#!/usr/bin/env python3
"""Hours a one-year exact-GP twin row takes on ORC with both fixes (issue 72, 2026-12-25): the re-timing for the ORC
plan. The both-fixes version of twin/out/checks/pace/pace_model.py.

    python twin/out/checks/acqopt/pace_both.py      # writes pace_both.json and prints it

Inputs (data/):
- facility_qnipv-w24_s0_both.calls.jsonl (facility_probe.py): every call the facility made to the qNIPV policy, daily
  plan, seed 0, both fixes, to day 109.8: the day, the results landed, the runs pending (equal to the facility's open
  requests at every call), CPU seconds by part;
- cost_<arm>_both*.json (decision_cost.py): one 16-run decision's CPU seconds by part at k results and m runs in flight.

The model, per arm:
- days to 109.8: qNIPV's measured decisions (the probe). UCB's first decisions see the facility's first backlog (115
  runs in flight at day 101.5, down to 2 by day 104); each is costed at the probe's (results, in flight) with the
  measured UCB cost at 9 results and 115 in flight scaled by (in flight / 115) squared, plus the steady cost at its
  results (stated: the square is an assumption, between the Cholesky's cube and the cross terms' linear growth);
- after day 109.8: a decision every 1 / RATE days (the probe's days 104 to 109.8), results growing at the probe's
  landing rate; each decision costs the measured search at its results (interpolated in results, flat past the GP's
  4,000-reading conditioning cap, about 414 results), plus the fit's share (the probe's refits, days 104 to 109.8)
  times the measured fit.

Runner CPU-seconds become ORC m12 hours with twin/orc/BRIEF.md's factor (1.73; the 2026-12-18 calibration found 1.33
to 1.73). The decision rate is the main uncertainty: the range uses 1.2 to 2.6 decisions a day (the old pace model's
1.17, and the probe's busiest days).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
ORC_FACTOR = 1.73
DAY_END = 365.25
COND_CAP_RESULTS = 414          # 4,000 readings (surrogates.ExactGP n_cond_max) at about 9.7 readings a result


def load_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()]


def load_costs():
    out = {}
    for p in sorted(DATA.glob("cost_*.json")):
        d = json.loads(p.read_text())
        for r in (d if isinstance(d, list) else d.get("points", [])):
            out[(r["arm"], int(r["k"]), int(r["m"]))] = r
    return out


def steady_curve(costs, arm):
    """(results, search CPU-s, fit CPU-s, peak MB) at m <= 16, by results."""
    best = {}
    for (a, k, m) in sorted(costs):                    # one point per k (the m = 16 one if both)
        if a == arm and m <= 16:
            best[k] = costs[(a, k, m)]
    ks = sorted(best)
    srch = [best[k]["cpu_s"] - best[k]["parts"].get("fit", 0.0) for k in ks]
    fit = [best[k]["parts"].get("fit", 0.0) for k in ks]
    mem = [best[k].get("maxrss_mb", 0.0) for k in ks]
    return np.array(ks, float), np.array(srch, float), np.array(fit, float), np.array(mem, float)


def model(arm, costs, calls, rate, factor=ORC_FACTOR):
    ks, srch, fit, mem = steady_curve(costs, arm)
    if len(ks) == 0:
        return None
    fit_cpu = float(np.mean(fit))

    def search_at(k):
        k = np.minimum(np.asarray(k, float), max(COND_CAP_RESULTS, ks.max()) if ks.max() >= COND_CAP_RESULTS
                       else COND_CAP_RESULTS)
        if ks.max() < COND_CAP_RESULTS:               # extrapolate on the last segment's power law to the cap
            k1, k2 = ks[-2], ks[-1]
            p = np.log(srch[-1] / srch[-2]) / np.log(k2 / k1)
            return np.where(k <= k2, np.interp(k, ks, srch), srch[-1] * (k / k2) ** p)
        return np.interp(k, ks, srch)

    costly = [c for c in calls if c.get("cpu_s", 0) > 1.0]
    late = [c for c in costly if 104.0 <= c["day"] <= 109.8]
    refit_share = sum(1 for c in late if (c.get("parts") or {}).get("fit", 0) > 1.0) / max(1, len(late))
    k_rate = (late[-1]["n_results"] - late[0]["n_results"]) / (late[-1]["day"] - late[0]["day"])
    day0, k0 = costly[-1]["day"], costly[-1]["n_results"]
    early_cpu = 0.0
    if arm == "qnipv":
        early_cpu = float(sum(c["cpu_s"] for c in calls))          # measured
    else:
        first = costs.get((arm, 9, 115))
        if first is None:
            return dict(arm=arm, missing="the cost at 9 results and 115 in flight")
        extra = first["cpu_s"] - float(search_at(9)) - fit_cpu      # what the 115 in-flight runs add
        for c in costly:
            m = c.get("n_pending") or 0
            fit_part = fit_cpu if (c.get("parts") or {}).get("fit", 0) > 1.0 else 0.2
            early_cpu += float(search_at(c["n_results"])) + fit_part + max(0.0, extra) * (m / 115.0) ** 2
    days = np.arange(day0 + 1.0 / rate, DAY_END, 1.0 / rate)
    k = k0 + k_rate * (days - day0)
    c = search_at(k) + refit_share * fit_cpu
    tot = early_cpu + float(c.sum())
    by = {str(d): round((early_cpu + float(c[days < d].sum())) * factor / 3600.0, 1) for d in (120, 150, 200, 250, 300, 365)}
    return dict(arm=arm, decisions_a_day=round(rate, 2), decisions=int(len(days) + len(costly)),
                results_a_day=round(k_rate, 1), results_at_year_end=int(k[-1]) if len(k) else k0,
                refit_share=round(refit_share, 2), fit_cpu_s=round(fit_cpu, 1),
                steady_decision_cpu_s=round(float(c[-1]), 1) if len(c) else None,
                early_cpu_s=round(early_cpu, 1), runner_cpu_h=round(tot / 3600.0, 1),
                m12_hours=round(tot * factor / 3600.0, 1), m12_hours_by_day=by,
                peak_mb_measured=round(float(mem.max()), 0),
                jobs_of_72h=int(np.ceil(tot * factor / 3600.0 / 70.0)))


def main() -> int:
    costs = load_costs()
    calls = load_jsonl(DATA / "facility_qnipv-w24_s0_both.calls.jsonl")
    costly = [c for c in calls if c.get("cpu_s", 0) > 1.0]
    late = [c for c in costly if 104.0 <= c["day"] <= 109.8]
    rate = (len(late) - 1) / (late[-1]["day"] - late[0]["day"])
    out = dict(orc_factor=ORC_FACTOR, probe=dict(first_decision_day=costly[0]["day"], last_day=calls[-1]["day"],
                                                 decisions=len(costly), cpu_s=round(sum(c["cpu_s"] for c in calls), 1),
                                                 pending_first=costly[0].get("n_pending"),
                                                 pending_last=costly[-1].get("n_pending"),
                                                 pending_log=calls[-1].get("pending_log")),
               decision_rate=round(rate, 2), arms={})
    for arm in ("qnipv", "ucb"):
        central = model(arm, costs, calls, rate)
        if central is None or "missing" in central:
            out["arms"][arm] = central or dict(arm=arm, missing="no decision-cost points")
            continue
        lo = model(arm, costs, calls, 1.2, factor=1.33)
        hi = model(arm, costs, calls, 2.6, factor=ORC_FACTOR)
        central["range_m12_hours"] = [lo["m12_hours"], hi["m12_hours"]]
        out["arms"][arm] = central
    old = HERE.parent / "pace" / "pace_1y.json"
    if old.exists():
        o = json.loads(old.read_text())["one_year"]
        out["before"] = {a: dict(m12_hours=o[a]["m12_hours"], fix1_alone_m12_hours=o[a]["if_inflight_cleared_m12_hours"],
                                 peak_gb_at_day=o[a]["peak_gb_at_day"]) for a in o}
    (HERE / "pace_both.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
