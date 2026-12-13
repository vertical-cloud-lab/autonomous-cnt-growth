"""Sizing the full grid from measured rows: CPU-hours, GPU-hours and wall time on ORC.

    python -m twin.bench size          # writes twin/out/bench/sizing.md and sizing.json from the committed rows

**What is measured.** Every row records its wall and CPU seconds (one thread a row under the portable pin, so CPU
seconds are the work, whatever else ran on the machine). Campaign-engine rows record the seconds at each checkpoint
(runs 28 to 58,540); twin rows record the CPU seconds at each of the policy's decisions against the simulated day,
and the scoring's CPU seconds (one exact-GP fit per report year).

**The model.**

* *Campaign engine* (``campaign70``): the arm's cumulative seconds against years, from its rows' checkpoints, averaged
  over seeds; inside the measured range it is interpolated, beyond it extrapolated linearly at the slope of the last
  measured year. Seven ten-year rows (``scaling``) measure every arm to ten years, so nothing is extrapolated there.
  These rows record wall seconds only (made before ``cpu_s`` existed), with three to six rows sharing four cores, so
  they overstate the work by up to about 1.5 times; that is kept as margin.
* *Twin*: per arm, the simulation's cumulative CPU seconds against the simulated day, from every row of the arm
  (seeds averaged at the same day). Beyond the measured day the cost per day is extrapolated as a power of the
  simulated day, fitted to the last half of the measured operating period (after the facility is ready): exponent 0
  is a constant cost a day (exact GP at its caps of 600 fitted and 4,000 conditioned points), 1 a cost a day growing
  with the data (the parts that touch every tested stripe: the recommendation, local candidates, qLogNEI's
  baseline). Exponents are clipped to [0, 2]. The scoring adds one exact-GP fit per report year (measured).
* *ORC*: the runner's core (AMD EPYC 9V45 under the AVX2 pin) against an ORC core is a planning factor,
  ``ORC_FACTOR`` = 1.5 (m8's older Xeons and m12's zen3 are slower per core); the smoke job's GP check (112 s here)
  measures it, and ``orc.sh submit`` should be sized with the measured ratio.
* *GPU*: none. The models are small dense algebra (at most 4,000 conditioned points and 600 fitted, 256 to 1,280
  candidates, 128 Monte Carlo samples), one thread a row; and the replay is bit for bit only under the CPU pin. A
  GPU job would need its own determinism check (cuBLAS and TF32 paths) and would not shorten the grid, whose cost is
  many independent rows, not one large matrix.
"""
from __future__ import annotations

import json
import math

YEAR_RUNS = 5854
YEAR_D = 365.25
ORC_FACTOR = 1.5                    # an ORC core's time over the runner's (planning; the smoke job measures it)
JOB_CPUS = 4                        # twin/orc/twin_slices.sbatch: 4 rows at once a job


# ------------------------------------------------------------------------------------------- campaign engine
def _arm_curve(engine: str, arm: str):
    """(years, cumulative seconds) points of the arm's measured rows, averaged over its seeds at each point."""
    from twin import bench as B
    pts = {}
    longest = 0.0
    for r in B.rows().values():
        c = r["cfg"]
        if c["engine"] != engine or c["arm"] != arm:
            continue
        cps = (r.get("timing") or {}).get("checkpoint_s") or []
        for n, s in cps:
            pts.setdefault(round(n / YEAR_RUNS, 4), []).append(s)
        pts.setdefault(round(c["years"], 4), []).append(r["timing"]["total_s"])
        longest = max(longest, c["years"])
    if not pts:
        return None, 0.0
    curve = sorted((y, sum(v) / len(v)) for y, v in pts.items())
    return curve, longest


C70_REF = {"sobol": "sobol", "grid": "sobol"}             # else qnipv: the arms measured to ten years


def _c70_estimate(c: dict) -> float | None:
    """Seconds of a campaign-engine row: the arm's own curve inside its measured range; past it, the arm's last
    measured point scaled by the ten-year curve of a measured arm of its kind (Sobol for the model-free arms, qNIPV
    for the GP arms), since the engine's decisions a year fall after year two and a straight line overstates."""
    curve, longest = _arm_curve(c["engine"], c["arm"])
    if not curve:
        return None
    y = c["years"]
    ref = C70_REF.get(c["arm"], "qnipv")
    if y > longest + 1e-9 and ref != c["arm"]:
        rcurve, rlong = _arm_curve(c["engine"], ref)
        if rcurve and rlong >= y - 1e-9:
            a = _c70_estimate(dict(c, years=longest))
            r0 = _c70_estimate(dict(c, arm=ref, years=longest))
            r1 = _c70_estimate(dict(c, arm=ref, years=y))
            if a and r0 and r1:
                return a * r1 / r0
    for (y0, s0), (y1, s1) in zip(curve, curve[1:]):
        if y0 <= y <= y1:
            return s0 + (s1 - s0) * (y - y0) / max(y1 - y0, 1e-9)
    if y <= curve[0][0]:
        return curve[0][1] * y / max(curve[0][0], 1e-9)
    ylast, slast = curve[-1]
    prev = [p for p in curve if p[0] <= ylast - 0.999]
    y0, s0 = prev[-1] if prev else curve[0]
    slope = (slast - s0) / max(ylast - y0, 1e-9)
    return slast + slope * (y - ylast)


# ------------------------------------------------------------------------------------------------------ twin
def _twin_rows(arm: str) -> list:
    from twin import bench as B
    return [r for r in B.rows().values() if r["cfg"]["engine"] == "twin" and r["cfg"]["arm"] == arm
            and (r.get("timing") or {}).get("decisions") is not None]


def _score_cost(case: str | None = None) -> float:
    """CPU seconds of one report year's scoring (median over twin rows with a report; the case's if it has some)."""
    from twin import bench as B
    v = {}
    for r in B.rows().values():
        if r["cfg"]["engine"] != "twin":
            continue
        t = r.get("timing") or {}
        n = sum(1 for y in B.REPORT_YEARS if y <= r["cfg"]["years"] + 1e-9)
        if n and t.get("cpu_s") is not None and t.get("sim_cpu_s") is not None:
            v.setdefault(r["cfg"]["arm"].split("+")[0], []).append((t["cpu_s"] - t["sim_cpu_s"]) / n)
    pool = v.get(case) or [x for xs in v.values() for x in xs]
    if not pool:
        return 30.0
    pool = sorted(pool)
    return pool[len(pool) // 2]


def _row_curve(r: dict):
    """(days, cumulative simulation CPU seconds), the ready day and the last measured day of one twin row."""
    t = r["timing"]
    pts = [(float(d[0]), float(d[3])) for d in t["decisions"]]
    end = r["cfg"]["years"] * YEAR_D
    pts.append((end, float(t.get("sim_cpu_s", pts[-1][1] if pts else 0.0))))
    ready = float((r.get("result") or {}).get("ready_day") or (pts[0][0] if pts else 0.0))
    return pts, ready, end


def _power_fit(pts, ready, end):
    """Cost a day as A * day^p over the last half of the operating period: (A, p) with p clipped to [0, 2]."""
    lo = ready + 0.5 * (end - ready)
    seg = [(d, s) for d, s in pts if d >= lo]
    if len(seg) < 4:
        seg = pts[-4:]
    # cost a day from differences over windows of a tenth of the segment
    w = max((seg[-1][0] - seg[0][0]) / 10.0, 1.0)
    xs, ys = [], []
    i = 0
    for j in range(len(seg)):
        while seg[j][0] - seg[i][0] > w:
            i += 1
        if j > i and seg[j][0] - seg[i][0] >= 0.5 * w:
            rate = (seg[j][1] - seg[i][1]) / (seg[j][0] - seg[i][0])
            if rate > 0:
                xs.append(math.log(0.5 * (seg[i][0] + seg[j][0]) - ready + 1.0))
                ys.append(math.log(rate))
    if len(xs) < 3:
        rate = (seg[-1][1] - seg[0][1]) / max(seg[-1][0] - seg[0][0], 1e-9)
        return max(rate, 0.0), 0.0, end
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    p = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx > 0 else 0.0
    p = min(max(p, 0.0), 2.0)
    # anchor the rate at the end of the measured period
    rate_end = math.exp(my + p * (math.log(end - ready + 1.0) - mx))
    return rate_end, p, end


def _twin_row_estimate(r: dict, years: float) -> tuple:
    """(simulation CPU s, extrapolated?) of one arm's row taken to ``years``."""
    pts, ready, end = _row_curve(r)
    D = years * YEAR_D
    if D <= end + 1e-6:
        prev = (0.0, 0.0)
        for d, s in pts:
            if d >= D:
                d0, s0 = prev
                return s0 + (s - s0) * (D - d0) / max(d - d0, 1e-9), False
            prev = (d, s)
        return pts[-1][1], False
    rate, p, end = _power_fit(pts, ready, end)
    x0, x1 = end - ready + 1.0, D - ready + 1.0
    if p == 0.0:
        extra = rate * (x1 - x0)
    else:                                   # integral of rate * (x / x0)^p from x0 to x1
        extra = rate * x0 / (p + 1.0) * ((x1 / x0) ** (p + 1.0) - 1.0)
    return pts[-1][1] + extra, True


def twin_estimate(arm: str, years: float) -> dict | None:
    """CPU seconds of one twin row of ``arm`` to ``years`` (simulation plus scoring), from the arm's measured rows."""
    from twin import bench as B
    rs = _twin_rows(arm)
    if not rs:
        return None
    longest = max(rs, key=lambda r: r["cfg"]["years"])["cfg"]["years"]
    use = [r for r in rs if r["cfg"]["years"] >= longest - 1e-9]       # extrapolate from the longest rows
    ests = [_twin_row_estimate(r, years) for r in use]
    sim = sum(e[0] for e in ests) / len(ests)
    exps = [_power_fit(*_row_curve(r))[1] for r in use]
    n_rep = sum(1 for y in B.REPORT_YEARS if y <= years + 1e-9)
    score = n_rep * _score_cost(arm.split("+")[0])
    rss = max(((r.get("timing") or {}).get("maxrss_mb") or 0.0) for r in use)
    return dict(cpu_s=sim + score, sim_cpu_s=sim, score_cpu_s=score, extrapolated=any(e[1] for e in ests),
                measured_to_years=round(longest, 3), n_rows=len(use), exponent=round(sum(exps) / len(exps), 2),
                maxrss_mb=rss or None)


# ------------------------------------------------------------------- twin arms too slow for a row here
def _dc():
    """decision_cost.json, with the arms of any decision_cost_<part>.json beside it (runs made in parallel)."""
    from twin import bench as B
    p = B.OUT / "decision_cost.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    for q in sorted(B.OUT.glob("decision_cost_*.json")):
        d.setdefault("arms", {}).update(json.loads(q.read_text()).get("arms", {}))
    return d


def _power(points):
    """(A, p) of cost = A * stripes^p through the measured (stripes, CPU s) points (least squares in logs)."""
    pts = [(n, c) for n, c in points if n > 0 and c > 0]
    if not pts:
        return None
    if len(pts) == 1:
        return pts[0][1], 0.0
    xs = [math.log(n) for n, _ in pts]
    ys = [math.log(c) for _, c in pts]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    p = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx > 0 else 0.0
    p = min(max(p, 0.0), 3.0)
    return math.exp(my - p * mx), p


def _cost_at(sz, n):
    """Steady CPU s of a decision at ``n`` stripes: interpolated between the measured sizes (held below the first),
    and beyond the last as a power of n with the exponent of the last measured segment (0: the arm's data cap holds
    the cost; above 0: work over every tested stripe that no cap bounds)."""
    pts = sorted((x["stripes"], x["steady_cpu_s"]) for x in sz)
    if n <= pts[0][0]:
        return pts[0][1]
    for (n0, c0), (n1, c1) in zip(pts, pts[1:]):
        if n <= n1:
            return c0 + (c1 - c0) * (n - n0) / max(n1 - n0, 1e-9)
    if len(pts) >= 2:
        (n0, c0), (n1, c1) = pts[-2], pts[-1]
        p = math.log(max(c1, 1e-9) / max(c0, 1e-9)) / math.log(n1 / n0) if n1 > n0 else 0.0
    else:
        p = 0.0
    p = min(max(p, 0.0), 3.0)
    return pts[-1][1] * (n / pts[-1][0]) ** p


def _last_exponent(sz):
    pts = sorted((x["stripes"], x["steady_cpu_s"]) for x in sz)
    if len(pts) < 2:
        return 0.0
    (n0, c0), (n1, c1) = pts[-2], pts[-1]
    return min(max(math.log(max(c1, 1e-9) / max(c0, 1e-9)) / math.log(n1 / n0), 0.0), 3.0) if n1 > n0 else 0.0


def dc_estimate(arm: str, years: float) -> dict | None:
    """CPU seconds of one row of ``proposed+<arm>`` to ``years`` from decision_cost.json: the steady cost a decision
    (``_cost_at``) summed over the decisions of the measured one-year history (its decisions and stripes an operating
    day held after year one), plus a refit at every 20 % of growth, the facility's own simulation and the scoring."""
    d = _dc()
    if not d or arm not in d.get("arms", {}) or not d["arms"][arm].get("sizes"):
        return None
    h = d["history"]
    sz = d["arms"][arm]["sizes"]
    ready = float(h.get("ready_day") or 91.0)
    op1 = float(h.get("years") or 1.0) * YEAR_D - ready      # operating days of the measured history (1 or 10 years)
    nd = (d["arms"][arm].get("decisions_a_year") or {}).get("decisions") or h["n_decisions"]
    r_dec = nd / op1                                        # decisions an operating day (fewer with a window)
    str_per_res = sum(x["stripes"] / (x["k"] + 3) for x in sz) / len(sz)
    r_str = h["n_results"] / op1 * str_per_res               # stripes an operating day
    D = max(years * YEAR_D - ready, 0.0)
    steps = 2000
    dt = D / steps
    steady = sum(_cost_at(sz, r_str * (i + 0.5) * dt) * r_dec * dt for i in range(steps))
    n_end = r_str * D
    n0 = max(sz[0]["stripes"], 21)
    refits = max(math.log(max(n_end, n0) / n0) / math.log(1.2), 0.0) + 1.0
    extra = [max(x["refit_cpu_s"] - x["steady_cpu_s"], 0.0) for x in sz]
    refit = refits * max(extra)
    sim = 11.4 * years                                       # the facility itself (measured, proposed+sobol)
    from twin import bench as B
    n_rep = sum(1 for y in B.REPORT_YEARS if y <= years + 1e-9)
    score = n_rep * _score_cost("proposed")
    peak = max(x.get("maxrss_mb") or 0.0 for x in sz)
    return dict(cpu_s=steady + refit + sim + score, steady_cpu_s=steady, refit_cpu_s=refit,
                exponent=round(_last_exponent(sz), 2), decisions=round(r_dec * D), stripes_end=round(n_end),
                measured_to_stripes=max(x["stripes"] for x in sz),
                cost_per_decision_end_s=round(_cost_at(sz, n_end), 2),
                extrapolated=n_end > max(x["stripes"] for x in sz) * 1.05, maxrss_mb_at_measured=peak or None)


# ------------------------------------------------------------------------------------------------- one row
def estimate(c: dict, tm=None) -> float | None:
    """Expected runner seconds of a row (any engine); None when the arm has no measured row or decision cost."""
    if c["engine"] == "twin":
        e = twin_estimate(c["arm"], c["years"])
        if e is None or e.get("measured_to_years", 0) < 0.9:
            case, pol = c["arm"].split("+", 1)
            de = dc_estimate(pol, c["years"]) if case == "proposed" else None
            if de is not None:
                return de["cpu_s"]
        return None if e is None else e["cpu_s"]
    return _c70_estimate(c)


# ------------------------------------------------------------------------------------------------- the grids
GRIDS = {
    # name: (engine, seeds, horizons in years that need rows, the bench's arm set). A row to 10 years also gives the
    # 1, 2 and 5-year reports (DEC-673), so the 5-year grids are subsets of the decade's work, sized for comparison.
    # What twin/orc/BRIEF.md plans:
    "initial_twin_window": ("twin", 12, (1.0,), "TWIN_WINDOW_INITIAL"),
    "initial_twin_gp_orc": ("twin", 12, (1.0,), "TWIN_GP_ORC"),
    "full_c70_10y": ("campaign70", 16, (10.0,), "C70_ARMS"),
    "full_twin_10y": ("twin", 16, (10.0,), "TWIN_DECADE"),
    "window_gp_10y": ("twin", 16, (10.0,), "TWIN_GP_WINDOW"),
    # sized, not planned:
    "full_c70_5y": ("campaign70", 16, (5.0,), "C70_ARMS"),
    "full_twin_5y": ("twin", 16, (5.0,), "TWIN_DECADE"),
    "window_gp_5y": ("twin", 16, (5.0,), "TWIN_GP_WINDOW"),
    "sparse_1y_as_written": ("twin", 12, (1.0,), "TWIN_SPARSE"),
    "sparse_10y_as_written": ("twin", 16, (10.0,), "TWIN_SPARSE"),
    "exact_gp_1y_as_written": ("twin", 12, (1.0,), "TWIN_EXACT_GP"),
    "exact_gp_10y_as_written": ("twin", 16, (10.0,), "TWIN_EXACT_GP"),
}


def table() -> dict:
    from twin import bench as B
    out = dict(orc_factor=ORC_FACTOR, job_cpus=JOB_CPUS, arms={}, grids={}, experiments={})
    for arm in B.TWIN_ARMS + B.TWIN_SPARSE_WINDOW + B.TWIN_GP_WINDOW:
        row = {}
        for y in (1.0, 2.0, 5.0, 10.0):
            e = twin_estimate(arm, y)
            row[f"{int(y)}y"] = None if e is None else dict(cpu_h=round(e["cpu_s"] / 3600.0, 4),
                                                            extrapolated=e["extrapolated"])
        e1 = twin_estimate(arm, 1.0)
        row["measured_to_years"] = e1["measured_to_years"] if e1 else None
        row["exponent"] = e1["exponent"] if e1 else None
        row["maxrss_mb"] = e1["maxrss_mb"] if e1 else None
        row["n_rows"] = e1["n_rows"] if e1 else 0
        if e1 is None or e1["measured_to_years"] < 0.9:          # from the decision costs instead
            case, pol = arm.split("+", 1)
            if case == "proposed" and dc_estimate(pol, 1.0) is not None:
                for y in (1.0, 2.0, 5.0, 10.0):
                    de = dc_estimate(pol, y)
                    row[f"{int(y)}y"] = dict(cpu_h=round(de["cpu_s"] / 3600.0, 4), extrapolated=de["extrapolated"])
                de = dc_estimate(pol, 1.0)
                row.update(source="decision_cost.json", exponent=de["exponent"],
                           maxrss_mb=de["maxrss_mb_at_measured"], measured_to_stripes=de["measured_to_stripes"],
                           stripes_1y=de["stripes_end"], stripes_10y=dc_estimate(pol, 10.0)["stripes_end"])
        out["arms"]["twin:" + arm] = row
    for arm in B.C70_ARMS:
        row = {}
        _, longest = _arm_curve("campaign70", arm)
        for y in (1.0, 2.0, 5.0, 10.0):
            s = _c70_estimate(B.cfg("campaign70", arm, 0, y))
            row[f"{int(y)}y"] = None if s is None else dict(cpu_h=round(s / 3600.0, 4),
                                                            extrapolated=y > longest + 1e-9)
        row["measured_to_years"] = longest
        out["arms"]["c70:" + arm] = row
    for g, (engine, seeds, horizons, set_name) in GRIDS.items():
        arms = tuple(getattr(B, set_name))
        tot, longest, missing, by_arm = 0.0, 0.0, [], {}
        for a in arms:
            s = 0.0
            for y in horizons:
                v = estimate(B.cfg(engine, a, 0, y))
                if v is None:
                    missing.append(a)
                    break
                s += v
                longest = max(longest, v)
            else:
                by_arm[a] = round(seeds * s / 3600.0, 2)
                tot += seeds * s
        runner_h = tot / 3600.0
        orc_h = runner_h * ORC_FACTOR
        out["grids"][g] = dict(engine=engine, arms=set_name, seeds=seeds, horizons=horizons,
                               rows=seeds * len(arms) * len(horizons),
                               runner_core_h=round(runner_h, 1), orc_core_h=round(orc_h, 1), gpu_h=0,
                               longest_row_orc_h=round(longest * ORC_FACTOR / 3600.0, 2), arms_without_rows=missing,
                               by_arm_runner_core_h=by_arm,
                               wall_h_with_jobs={str(n): round(max(orc_h / (JOB_CPUS * n),
                                                                   longest * ORC_FACTOR / 3600.0), 1)
                                                 for n in (10, 25, 50)})
    for name, e in B.EXPERIMENTS.items():
        try:
            cs = B.cfgs_of(name)
        except Exception:
            continue
        have = B.rows()
        secs = [estimate(c) for c in cs]
        left = [s for c, s in zip(cs, secs) if B.run_id(c) not in have]
        known = [s for s in secs if s is not None]
        out["experiments"][name] = dict(engine=e["engine"], rows=len(cs), rows_made=len(cs) - len(left),
                                        years=round(e["years"], 4),
                                        runner_core_h=round(sum(known) / 3600.0, 2) if known else None,
                                        rows_without_estimate=len(cs) - len(known))
    return out


def _f(v, nd=1):
    return "n/a" if v is None else f"{v:,.{nd}f}"


def write() -> str:
    from twin import bench as B
    t = table()
    L = ["# Sizing the CNT twin's grids", "",
         "Made by `python -m twin.bench size` from the committed rows (`twin/out/bench/runs/`); the model is in "
         "`twin/sizing.py`'s docstring. Everything is simulated. Hours are CPU core-hours (one thread a row); "
         f"ORC hours are the runner's times {ORC_FACTOR} (a planning factor the smoke job's GP check replaces). "
         "No grid needs a GPU (see the docstring).", "",
         "## The grids", "",
         "| Grid | Engine | Arms | Seeds | Horizons (years) | Rows | Runner core-h | ORC core-h | GPU-h | Longest row on ORC "
         "(h) | Wall on ORC with 10 / 25 / 50 four-core jobs (h) | Arms without a measured row |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g, d in t["grids"].items():
        w = d["wall_h_with_jobs"]
        L.append(f"| {g} | {d['engine']} | `{d['arms']}` | {d['seeds']} | {', '.join(f'{h:g}' for h in d['horizons'])} | "
                 f"{d['rows']} | "
                 f"{_f(d['runner_core_h'])} | {_f(d['orc_core_h'])} | 0 | {_f(d['longest_row_orc_h'], 2)} | "
                 f"{w['10']} / {w['25']} / {w['50']} | {', '.join(d['arms_without_rows']) or 'none'} |")
    L += ["", "## One row, by arm (runner CPU-hours; * extrapolated past the measured horizon)", "",
          "| Arm | 1 year | 2 years | 5 years | 10 years | Measured to (years) | Cost-a-day exponent | Peak memory (MB) |"
          " Rows |", "|---|---|---|---|---|---|---|---|---|"]
    for a, d in t["arms"].items():
        cells = []
        for k in ("1y", "2y", "5y", "10y"):
            v = d.get(k)
            cells.append("n/a" if v is None else f"{v['cpu_h']:.3f}{'*' if v['extrapolated'] else ''}")
        L.append(f"| {a} | " + " | ".join(cells) + f" | {d.get('measured_to_years')} | {d.get('exponent', '')} | "
                 f"{d.get('maxrss_mb') or ''} | {d.get('n_rows', '')} |")
    L += ["", "## Experiments in `twin/bench.py`", "",
          "| Experiment | Engine | Rows | Made | Years | Runner core-h (all rows) | Rows without an estimate |",
          "|---|---|---|---|---|---|---|"]
    for name, e in t["experiments"].items():
        L.append(f"| {name} | {e['engine']} | {e['rows']} | {e['rows_made']} | {e['years']:g} | "
                 f"{_f(e['runner_core_h'], 2)} | {e['rows_without_estimate']} |")
    text = "\n".join(L) + "\n"
    B.OUT.mkdir(parents=True, exist_ok=True)
    (B.OUT / "sizing.md").write_text(text)
    (B.OUT / "sizing.json").write_text(json.dumps(t, indent=1) + "\n")
    return text
