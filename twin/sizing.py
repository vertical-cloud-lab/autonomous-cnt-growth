"""Sizing the full grid from measured rows: CPU-hours, GPU-hours and wall time on ORC.

    python -m twin.bench size          # writes twin/out/bench/sizing.md and sizing.json from the committed rows

**What is measured.** Every row records its wall and CPU seconds (one thread a row under the portable pin, so CPU
seconds are the work, whatever else ran on the machine). Campaign-engine rows record the seconds at each checkpoint
(runs 28 to 58,540); twin rows record the CPU seconds at each of the policy's decisions against the simulated day,
and the scoring's CPU seconds (one exact-GP fit per report year).

**The model.**

* *Campaign engine* (``campaign70``): the arm's cumulative seconds against years, from its rows' checkpoints, averaged
  over seeds; inside the measured range it is interpolated; past it, the arm's last measured point is scaled by the
  ten-year curve of a measured arm of its kind (``C70_REF``: Sobol for the model-free arms, qNIPV for the GP arms).
  Ten-year rows (``scaling``, seed 0) measure sobol, qnipv and qnipv_cost; grid, ucb, ei and hybrid have one-year
  rows. The rows made on the AMD runner record wall seconds only (made before ``cpu_s`` existed), with three to six
  rows sharing four cores, so they overstate the work by up to about 1.5 times; that is kept as margin.
* *Twin*: per arm, the simulation's cumulative CPU seconds against the simulated day, from every row of the arm
  (seeds averaged at the same day). Beyond the measured day the cost per day is extrapolated as a power of the
  simulated day, fitted to the last half of the measured operating period (after the facility is ready): exponent 0
  is a constant cost a day (exact GP at its caps of 600 fitted and 4,000 conditioned points), 1 a cost a day growing
  with the data (the parts that touch every tested stripe: the recommendation, local candidates, qLogNEI's
  baseline). Exponents are clipped to [0, 2]. The scoring adds one exact-GP fit per report year (measured).
* *ORC*: an ORC core's time over the runner's core (an Intel Xeon 6975P-C under the portable pin since 2026-12-13;
  the first rows were made on an AMD EPYC 9V45) is ``ORC_FACTOR``. It is measured, in twin/out/bench/orc_factor.json:
  the ORC session's GP checks (130 s on the Intel runner, twin/out/checks/gpcheck_runner.json) and its calibration
  rows against the runner's rows of the same arm, seed and day, taking the largest ratio (the safe side). Before any
  ORC job had run it was a planning factor of 1.5 (``PLANNING_FACTOR``). Rows made on ORC (their ``env`` has ORC's
  CPU model and glibc) are put into the runner's seconds by dividing by the factor, so the sizes give back exactly
  the seconds ORC measured for them (``_rows``).
* *GPU*: none. The models are small dense algebra (at most 4,000 conditioned points and 600 fitted, 256 to 1,280
  candidates, 128 Monte Carlo samples), one thread a row; and the replay is bit for bit only under the CPU pin. A
  GPU job would need its own determinism check (cuBLAS and TF32 paths) and would not shorten the grid, whose cost is
  many independent rows, not one large matrix.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

YEAR_RUNS = 5854
YEAR_D = 365.25
PLANNING_FACTOR = 1.5               # an ORC core's time over the runner's, before ORC measured it
JOB_CPUS = 4                        # twin/orc/twin_slices.sbatch: 4 rows at once a job


def _orc_measured() -> dict | None:
    """twin/out/bench/orc_factor.json (written from an ORC session's GP checks and calibration rows), or None."""
    p = Path(os.environ.get("TWIN_BENCH_OUT", Path(__file__).resolve().parent / "out" / "bench")) / "orc_factor.json"
    return json.loads(p.read_text()) if p.exists() else None


ORC = _orc_measured()
ORC_FACTOR = float(ORC["factor"]) if ORC else PLANNING_FACTOR   # an ORC core's time over the runner's


def made_on_orc(r: dict) -> bool:
    """Whether a row was made on ORC: its CPU model and glibc are those orc_factor.json measured (ORC's RHEL 9
    nodes; the runners' Ubuntu has another glibc, and one runner type has the same AMD EPYC 7763)."""
    if not ORC:
        return False
    e = r.get("env") or {}
    return any(e.get("cpu") == m["cpu"] and e.get("glibc") == m["glibc"] for m in ORC.get("machines", []))


_TIMES = ("total_s", "cpu_s", "sim_s", "sim_cpu_s", "score_s", "acquisition_s", "facility_wall_s")


def _in_runner_seconds(r: dict) -> dict:
    """A row with its seconds in the runner's: a row made on ORC has every time divided by ``ORC_FACTOR``, so that
    the sizes (the runner's seconds times ``ORC_FACTOR``) give back the seconds it took on ORC."""
    if not made_on_orc(r):
        return r
    t = dict(r.get("timing") or {})
    for k in _TIMES:
        if t.get(k) is not None:
            t[k] = t[k] / ORC_FACTOR
    if t.get("checkpoint_s"):
        t["checkpoint_s"] = [[n, s / ORC_FACTOR] for n, s in t["checkpoint_s"]]
    if t.get("decisions"):
        t["decisions"] = [[d[0], d[1], d[2] / ORC_FACTOR, d[3] / ORC_FACTOR] + list(d[4:]) for d in t["decisions"]]
    return dict(r, timing=t)


_ROWS: dict | None = None


def _rows() -> dict:
    """Every committed row (``bench.rows``), read once, with the rows made on ORC in the runner's seconds."""
    global _ROWS
    if _ROWS is None:
        from twin import bench as B
        _ROWS = {k: _in_runner_seconds(r) for k, r in B.rows().items()}
    return _ROWS


# ------------------------------------------------------------------------------------------- campaign engine
def _arm_curve(engine: str, arm: str):
    """(years, cumulative seconds) points of the arm's measured rows, averaged over its seeds at each point."""
    pts = {}
    longest = 0.0
    for r in _rows().values():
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


_INHERITED: set | None = None


def _inherited() -> set:
    """Run ids whose ``maxrss_mb`` is not their own. A worker process makes rows one after another and a row reports
    the process's high-water mark, so a row whose peak equals an earlier row's in the same rows file (to the 0.1 MB
    the rows keep) only repeats it (tiny_twin: the sparse-GP and conventional rows after the exact-GP row)."""
    global _INHERITED
    if _INHERITED is None:
        from twin import bench as B
        _INHERITED = set()
        for p in sorted(B.RUNS.glob("*.jsonl")) if B.RUNS.exists() else []:
            seen = set()
            for r in B._lines(p):
                v = (r.get("timing") or {}).get("maxrss_mb")
                if v is None:
                    continue
                if v in seen:
                    _INHERITED.add(r["run_id"])
                seen.add(v)
    return _INHERITED


def _rss(rows) -> float:
    """The largest peak of the rows that is their own (0.0 if none is)."""
    return max([((r.get("timing") or {}).get("maxrss_mb") or 0.0) for r in rows if r["run_id"] not in _inherited()]
               + [0.0])


BASE_RSS_MB = 400.0     # a twin row with a model-free policy (proposed+sobol: 320 to 400 MB)


def _releases(r) -> bool:
    """A twin row whose model is twin/surrogates.py's ExactGP or TwoOutput (every twin arm but the sparse ones). Since
    issue 72 (after PR 102) each of their fits frees the model it replaces (surrogates.release), so such a row's
    memory no longer grows with its fits (twin/out/checks/memory/)."""
    return r["cfg"]["engine"] == "twin" and "+sparse_" not in r["cfg"]["arm"]


def _plan_peak(r) -> float:
    """One plan's measured peak for the row's arm (decision_cost.json, the largest over its data sizes), or 0.0."""
    key = _dc_key(r["cfg"]["arm"])
    arm = ((_dc() or {}).get("arms") or {}).get(key) if key else None
    return max([s.get("maxrss_mb") or 0.0 for s in (arm or {}).get("sizes", [])] + [0.0])


def _rss_at(rows, years: float) -> float:
    """The largest own peak of the rows taken to ``years``.

    Exact-GP twin rows (``_releases``): a row made before issue 72's fix kept every model it had fitted, with the
    caches its predictions built (6.3 GB at day 120 after 50 fits on the runner, 74 GB at day 200 on ORC), so its
    peak overstates what the row needs now. Since the fix a row holds one model at a time and peaks where one plan
    does: the reruns stayed under 1.7 GB to day 95 and 120 (twin/out/checks/memory/), and one plan alone peaks at
    4,009 MB (qNIPV) and 4,348 MB (UCB) at any data size (decision_cost.json). So such a row's peak is capped at its
    arm's plan peak and does not grow with its fits. Other model-based rows (the sparse GP's own fits, the campaign
    run's engine) still grow past their horizon by the memory a fit left behind (their peak above a model-free row's,
    over their fits) times the fits still to come at the row's rate of fits a day. Rows without fits keep their
    peak."""
    best = 0.0
    for r in rows:
        if r["run_id"] in _inherited():
            continue
        t = r.get("timing") or {}
        m, fits = t.get("maxrss_mb") or 0.0, t.get("n_fits") or 0
        if not m:
            continue
        if fits and _releases(r):
            m = min(m, _plan_peak(r) or m)
        elif fits and t.get("decisions"):
            _, ready, end = _row_curve(r)
            D = years * YEAR_D
            if D > end + 1e-6 and end > ready:
                m += max(m - BASE_RSS_MB, 0.0) / fits * fits / (end - ready) * (D - end)
        best = max(best, m)
    return best


# ------------------------------------------------------------------------------------------------------ twin
def _twin_rows(arm: str) -> list:
    return [r for r in _rows().values() if r["cfg"]["engine"] == "twin" and r["cfg"]["arm"] == arm
            and (r.get("timing") or {}).get("decisions") is not None]


def _score_cost(case: str | None = None) -> float:
    """CPU seconds of one report year's scoring (median over twin rows with a report; the case's if it has some)."""
    from twin import bench as B
    v = {}
    for r in _rows().values():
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


def _power_estimate(arm: str, years: float, rs: list) -> dict:
    """The arm's measured rows taken to ``years`` with their own cost-a-day power law (arms with no decision cost:
    the model-free arms and the manual lab)."""
    from twin import bench as B
    longest = max(rs, key=lambda r: r["cfg"]["years"])["cfg"]["years"]
    use = [r for r in rs if r["cfg"]["years"] >= longest - 1e-9]       # extrapolate from the longest rows
    ests = [_twin_row_estimate(r, years) for r in use]
    sim = sum(e[0] for e in ests) / len(ests)
    exps = [_power_fit(*_row_curve(r))[1] for r in use]
    n_rep = sum(1 for y in B.REPORT_YEARS if y <= years + 1e-9)
    score = n_rep * _score_cost(arm.split("+")[0])
    rss = _rss_at(use, years)
    return dict(cpu_s=sim + score, sim_cpu_s=sim, score_cpu_s=score, extrapolated=any(e[1] for e in ests),
                measured_to_years=round(longest, 3), n_rows=len(use), exponent=round(sum(exps) / len(exps), 2),
                maxrss_mb=rss or None, calib=None, source="rows (own power law)" if any(e[1] for e in ests)
                else "rows")


def _base_at(day: float) -> float:
    """CPU s of the facility's own simulation to ``day`` (the cheapest policy's rows, proposed+sobol): its measured
    curve, and past it the last measured year's rate."""
    rs = _twin_rows("proposed+sobol")
    if not rs:
        return 11.4 * day / YEAR_D
    r = max(rs, key=lambda r: r["cfg"]["years"])
    pts, _, end = _row_curve(r)
    if day <= end + 1e-6:
        prev = (0.0, 0.0)
        for d, s in pts:
            if d >= day:
                d0, s0 = prev
                return s0 + (s - s0) * (day - d0) / max(d - d0, 1e-9)
            prev = (d, s)
        return pts[-1][1]
    lo = [p for p in pts if p[0] <= end - YEAR_D + 1.0] or pts[:1]
    rate = (pts[-1][1] - lo[-1][1]) / max(pts[-1][0] - lo[-1][0], 1e-9)
    return pts[-1][1] + rate * (day - end)


def _dc_key(arm: str) -> str | None:
    case, pol = arm.split("+", 1)
    return pol if case == "proposed" else None


# Child 4's exact-GP UCB and qLogNEI score their candidates directly (one joint posterior with every pending run at
# every greedy step) up to TABULATE_ABOVE tested stripes, and on one tabulated posterior a decision above it
# (twin/policies.py, GPArm._propose). decision_cost.py measures the tabulated path (858 stripes and up), so below the
# switch a row pays a fixed cost the model doesn't describe: such an arm is calibrated on its rows past the switch,
# with a quarter more results for runs that end untested.
SWITCH_STRIPES = {"ucb": 512, "qlognei": 512, "ucb-w24": 512, "qlognei-w24": 512}
STRIPES_A_RUN = 3


def _late_calibration(rows: list, key: str, H: float) -> dict | None:
    """The arm's calibration on the part of its rows past the policy's switch: measured policy CPU seconds there over
    the model's, with the day the part starts; None without a switch or when the rows don't pass it."""
    thr = SWITCH_STRIPES.get(key)
    if not thr:
        return None
    n0 = math.ceil(thr / STRIPES_A_RUN * 1.25)
    meas, model, days = [], [], []
    for r in rows:
        dec = (r.get("timing") or {}).get("decisions") or []
        start = next((x for x in dec if x[1] >= n0), None)
        if start is None or sum(1 for x in dec if x[1] >= n0) < 5:
            continue
        day0, cpu0 = float(start[0]), float(start[3])
        m = (r["timing"]["sim_cpu_s"] - cpu0) - (_base_at(H * YEAR_D) - _base_at(day0))
        d = dc_policy(key, H)["cpu_s"] - dc_policy(key, day0 / YEAR_D)["cpu_s"]
        if d > 0:
            meas.append(max(m, 0.0)); model.append(d); days.append(day0)
    if not meas:
        return None
    return dict(calib=sum(meas) / sum(model), from_day=round(sum(days) / len(days), 1), from_results=n0)


def twin_estimate(arm: str, years: float) -> dict | None:
    """CPU seconds of one twin row of ``arm`` to ``years`` (simulation plus scoring).

    Model-based arms of the autonomous cell (those with a decision cost in decision_cost.json): the facility's own
    simulation (``_base_at``), plus the policy's CPU seconds, plus the scoring. The policy's part is measured inside
    the facility up to the arm's longest committed row (H), and past H it follows the decision-cost model (the steady
    cost of a plan at the data's size, measured to 87,000 stripes on a ten-year history, times the decisions an
    operating day, plus the refits) scaled by the arm's calibration: its measured policy seconds to H over the model's
    (``calib``; below 1 when the facility often asks for a plan with nothing new to learn, which child 4's policies
    answer without a refit). An arm with no row is the model alone (``calib`` None). Other arms: ``_power_estimate``."""
    from twin import bench as B
    rs = _twin_rows(arm)
    key = _dc_key(arm)
    if key is None or dc_policy(key, years) is None:
        return _power_estimate(arm, years, rs) if rs else None
    n_rep = sum(1 for y in B.REPORT_YEARS if y <= years + 1e-9)
    score = n_rep * _score_cost("proposed")
    dcp = dc_policy(key, years)
    if rs:
        H = max(r["cfg"]["years"] for r in rs)
        use = [r for r in rs if r["cfg"]["years"] >= H - 1e-9]
        meas = sum(max(r["timing"]["sim_cpu_s"] - _base_at(H * YEAR_D), 0.0) for r in use) / len(use)
        rss = _rss_at(use, years)
        if years <= H + 1e-9:
            sim = sum(_twin_row_estimate(r, years)[0] for r in use) / len(use)
            return dict(cpu_s=sim + score, sim_cpu_s=sim, score_cpu_s=score, extrapolated=False,
                        measured_to_years=round(H, 3), n_rows=len(use), exponent=dcp["exponent"],
                        maxrss_mb=rss or None, calib=None, source="rows")
        dH = dc_policy(key, H)["cpu_s"]
        late = _late_calibration(use, key, H)
        calib = late["calib"] if late else (meas / dH if dH > 0 else 1.0)
        policy = meas + calib * (dcp["cpu_s"] - dH)
        src = f"rows to {H * YEAR_D:.0f} d, then decision_cost x {calib:.2f}" + (
            f" (calibrated from day {late['from_day']:.0f}, past the switch to one tabulated posterior)" if late else "")
    else:
        H, use, rss, calib = 0.0, [], 0.0, None
        policy = dcp["cpu_s"]
        src = "decision_cost only (no row: uncalibrated)"
    sim = _base_at(years * YEAR_D) + policy
    return dict(cpu_s=sim + score, sim_cpu_s=sim, score_cpu_s=score, extrapolated=True,
                measured_to_years=round(H, 3), n_rows=len(use), exponent=dcp["exponent"],
                maxrss_mb=max(rss, dcp.get("maxrss_mb") or 0.0) or None, calib=None if calib is None
                else round(calib, 3), source=src, decisions=dcp["decisions"], stripes_end=dcp["stripes_end"],
                cost_per_decision_end_s=dcp["cost_per_decision_end_s"], measured_to_stripes=dcp["measured_to_stripes"])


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


def dc_policy(arm: str, years: float) -> dict | None:
    """The policy's CPU seconds in a row of ``proposed+<arm>`` to ``years``, from decision_cost.json: the steady cost
    of a decision (``_cost_at``) summed over the decisions the measured history makes an operating day (with the
    window, its plans: ``count_decisions`` on the facility's recorded asks), as the stripes grow at the history's
    rate, plus a refit at every 20 % of growth. No facility and no scoring (``twin_estimate`` adds both)."""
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
    refits = (max(math.log(max(n_end, n0) / n0) / math.log(1.2), 0.0) + 1.0) if D > 0 else 0.0
    extra = [max(x["refit_cpu_s"] - x["steady_cpu_s"], 0.0) for x in sz]
    refit = refits * max(extra)
    peak = max(x.get("maxrss_mb") or 0.0 for x in sz)
    return dict(cpu_s=steady + refit, steady_cpu_s=steady, refit_cpu_s=refit,
                exponent=round(_last_exponent(sz), 2), decisions=round(r_dec * D), stripes_end=round(n_end),
                measured_to_stripes=max(x["stripes"] for x in sz),
                cost_per_decision_end_s=round(_cost_at(sz, n_end), 2),
                extrapolated=n_end > max(x["stripes"] for x in sz) * 1.05, maxrss_mb=peak or None)


# ------------------------------------------------------------------------------------------------- one row
def estimate(c: dict, tm=None) -> float | None:
    """Expected runner seconds of a row (any engine); None when the arm has no measured row or decision cost."""
    if c["engine"] == "twin":
        e = twin_estimate(c["arm"], c["years"])
        return None if e is None else e["cpu_s"]
    if c["engine"] == "loop":                  # policy-loop campaigns: the plan states its own estimates
        return None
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


# The ORC plans of twin/orc/BRIEF.md, in the order they are submitted: (order, tier, plan, experiments, what).
# Tier 1 is what the comparison needs; tier 2 only if Sterling's comment asks for it.
ORC_PLANS = (
    (1, 1, "twin-window-1y", ("initial_twin_window",),
     "the model-based arms with child 4's daily plan (three sparse GPs, qNIPV and UCB), one year, 12 seeds"),
    (2, 1, "twin-decade", ("full_twin",),
     "the cheap arms and the sparse-GP arms with the daily plan, ten years (reports at 1, 2, 5 and 10), 16 seeds"),
    (3, 1, "c70-decade", ("full",), "the campaign engine's seven arms, ten years, 16 seeds"),
    (4, 2, "twin-gp-decade", ("full_twin_gp",), "the exact-GP qNIPV and UCB with the daily plan, ten years, 16 seeds"),
    (5, 2, "twin-gp-asis-1y", ("initial_twin_gp",),
     "qNIPV as written (a decision at every ask: what the daily plan costs in quality), one year, 12 seeds"),
)
SMOKE_PLAN = ("orc-smoke", ("tiny", "smoke_orc"))
JOBS_AT_ONCE = 25


FAR_STRETCH = 3.0  # a row whose horizon is more than this many times its arm's measured horizon gets the wide margin


def _stretch(c: dict) -> float:
    """How far past its arm's measured horizon a row's estimate reaches (1 when the horizon was measured; infinite
    for an arm sized from its decision cost alone, with no row of its own)."""
    if c["engine"] != "twin":
        return 1.0
    m = (twin_estimate(c["arm"], c["years"]) or {}).get("measured_to_years") or 0.0
    return max(1.0, c["years"] / m) if m else math.inf


def _margin(c: dict) -> float:
    """TIME's margin on a row: a fifth more, or twice the estimate when the row reaches past FAR_STRETCH times its
    arm's measured horizon (a row is atomic, so a row cut off at TIME is lost whole)."""
    return 2.0 if _stretch(c) > FAR_STRETCH else 1.2


def _plan_settings(longest_orc_h: float, limit_orc_h: float, peak_mb: float) -> dict:
    """A plan's Slurm settings. Jobs are packed to `pack_h`: the longest row on ORC with a fifth more and half an
    hour, in whole hours (`hours_runner` is that in runner hours, what `twin.bench plan --hours` takes), so a
    worker's share of a job is about 0.85 `pack_h`. A job stops starting rows at TIME less a fifth more than the
    longest row and a quarter hour (orc.sh hours_for, with ORC_FACTOR set), so TIME is that share plus that reserve;
    and at least the longest row with its margin (`_margin`, already applied in `limit_orc_h`) and half an hour,
    for a row that starts with the job. A wider limit is slack, not room for more rows. MEM covers four rows at their
    peak with a quarter more, in 8 GB steps, at least 16 GB."""
    pack = max(1, math.ceil(longest_orc_h * 1.2 + 0.5))
    h = max(math.ceil(0.85 * pack + 1.2 * longest_orc_h + 0.25), math.ceil(limit_orc_h + 0.5))
    time_s = f"{h // 24}-{h % 24:02d}:00:00" if h >= 24 else f"{h:02d}:00:00"
    mem = max(16, 8 * math.ceil(JOB_CPUS * (peak_mb or 1000.0) * 1.25 / 1024.0 / 8))
    return dict(time_h=h, time=time_s, pack_h=pack, mem_gb=mem, hours_runner=round(pack / ORC_FACTOR, 2))


def plan_rows(experiments) -> list:
    """(config, runner seconds or None) of every run of the experiments without a committed row."""
    from twin import bench as B
    have = _rows()
    out = []
    for n in experiments:
        for c in B.cfgs_of(n):
            if B.run_id(c) not in have:
                out.append((c, estimate(c)))
    return out


def _peak(c: dict) -> float:
    if c["engine"] == "twin":
        e = twin_estimate(c["arm"], c["years"])
        return (e or {}).get("maxrss_mb") or 0.0
    return _rss([r for r in _rows().values() if r["cfg"]["engine"] == c["engine"] and r["cfg"]["arm"] == c["arm"]])


def table() -> dict:
    from twin import bench as B
    out = dict(orc_factor=ORC_FACTOR, orc_factor_measured=bool(ORC), job_cpus=JOB_CPUS, jobs_at_once=JOBS_AT_ONCE,
               arms={}, grids={}, experiments={}, plans={}, tiers={})
    for arm in B.TWIN_ARMS + B.TWIN_SPARSE_WINDOW + B.TWIN_GP_WINDOW:
        row = {}
        for y in (1.0, 2.0, 5.0, 10.0):
            e = twin_estimate(arm, y)
            row[f"{int(y)}y"] = None if e is None else dict(cpu_h=round(e["cpu_s"] / 3600.0, 4),
                                                            extrapolated=e["extrapolated"])
        e10 = twin_estimate(arm, 10.0) or {}
        for k in ("measured_to_years", "exponent", "maxrss_mb", "n_rows", "calib", "source", "stripes_end",
                  "cost_per_decision_end_s", "measured_to_stripes", "decisions"):
            row[k] = e10.get(k)
        out["arms"]["twin:" + arm] = row
    for arm in B.C70_ARMS:
        row = {}
        _, longest = _arm_curve("campaign70", arm)
        for y in (1.0, 2.0, 5.0, 10.0):
            sec = _c70_estimate(B.cfg("campaign70", arm, 0, y))
            row[f"{int(y)}y"] = None if sec is None else dict(cpu_h=round(sec / 3600.0, 4),
                                                              extrapolated=y > longest + 1e-9)
        row["measured_to_years"] = longest
        out["arms"]["c70:" + arm] = row
    for g, (engine, seeds, horizons, set_name) in GRIDS.items():
        arms = tuple(getattr(B, set_name))
        tot, longest, missing, by_arm = 0.0, 0.0, [], {}
        for a in arms:
            sec = 0.0
            for y in horizons:
                v = estimate(B.cfg(engine, a, 0, y))
                if v is None:
                    missing.append(a)
                    break
                sec += v
                longest = max(longest, v)
            else:
                by_arm[a] = round(seeds * sec / 3600.0, 2)
                tot += seeds * sec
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
    for order, tier, name, exps, what in ((0, 0, SMOKE_PLAN[0], SMOKE_PLAN[1], "the smoke test"),) + ORC_PLANS:
        pr = plan_rows(exps)
        secs = [v for _, v in pr if v is not None]
        runner_h = sum(secs) / 3600.0
        longest = max(secs) / 3600.0 if secs else 0.0
        peak = max([_peak(c) for c, _ in pr] + [0.0])
        limit_h = max([v * _margin(c) / 3600.0 for c, v in pr if v is not None] + [0.0])
        st = _plan_settings(longest * ORC_FACTOR, limit_h * ORC_FACTOR, peak)
        by_arm = {}
        for c, v in pr:
            a = by_arm.setdefault(c["arm"], dict(rows=0, runner_core_h=0.0, row_runner_h=0.0))
            a["rows"] += 1
            a["runner_core_h"] = round(a["runner_core_h"] + (v or 0.0) / 3600.0, 3)
            a["row_runner_h"] = round(max(a["row_runner_h"], (v or 0.0) / 3600.0), 3)
        orc_h = runner_h * ORC_FACTOR
        out["plans"][name] = dict(order=order, tier=tier, experiments=list(exps), what=what, rows=len(pr),
                                  rows_without_estimate=sum(1 for _, v in pr if v is None),
                                  runner_core_h=round(runner_h, 2), orc_core_h=round(orc_h, 1),
                                  longest_row_runner_h=round(longest, 2),
                                  longest_row_orc_h=round(longest * ORC_FACTOR, 2), peak_row_mb=round(peak),
                                  wall_h_25=round(max(orc_h / (JOB_CPUS * JOBS_AT_ONCE), longest * ORC_FACTOR), 1),
                                  by_arm=by_arm, **st)
    for tier in (1, 2):
        ps = [d for d in out["plans"].values() if d["tier"] == tier]
        orc_h = sum(d["orc_core_h"] for d in ps)
        longest = max([d["longest_row_orc_h"] for d in ps] + [0.0])
        out["tiers"][str(tier)] = dict(plans=[n for n, d in out["plans"].items() if d["tier"] == tier],
                                       rows=sum(d["rows"] for d in ps), orc_core_h=round(orc_h, 1),
                                       runner_core_h=round(sum(d["runner_core_h"] for d in ps), 1),
                                       longest_row_orc_h=round(longest, 2),
                                       wall_h_25=round(max(orc_h / (JOB_CPUS * JOBS_AT_ONCE), longest), 1))
    for name, e in B.EXPERIMENTS.items():
        try:
            cs = B.cfgs_of(name)
        except Exception:
            continue
        have = _rows()
        secs = [estimate(c) for c in cs]
        left = [sec for c, sec in zip(cs, secs) if B.run_id(c) not in have]
        known = [sec for sec in secs if sec is not None]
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
         "Made by `python -m twin.bench size` from the committed rows (`twin/out/bench/runs/`) and the decision costs "
         "(`twin/out/bench/decision_cost*.json`); the model is in `twin/sizing.py` (`twin_estimate`). Everything is "
         "simulated. Hours are CPU core-hours (one thread a row); ORC hours are the runner's times "
         + (f"{ORC_FACTOR}, ORC's factor measured on {ORC['machines'][0]['cpu']} nodes "
            f"(`twin/out/bench/orc_factor.json`); rows made on ORC count at the seconds they took there."
            if ORC else f"{ORC_FACTOR} (a planning factor the smoke job's GP check replaces).")
         + " No grid needs a GPU.", "",
         "## The ORC plans (what twin/orc/BRIEF.md submits; rows already committed are left out)", "",
         "| Order | Tier | Plan | Rows | Runner core-h | ORC core-h | Longest row on ORC (h) | Wall with 25 jobs (h) "
         "| TIME | MEM | Peak a row (MB) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, d in sorted(t["plans"].items(), key=lambda kv: kv[1]["order"]):
        L.append(f"| {d['order'] or 'smoke'} | {d['tier'] or ''} | {n} | {d['rows']} | {_f(d['runner_core_h'])} | "
                 f"{_f(d['orc_core_h'])} | {_f(d['longest_row_orc_h'], 2)} | {_f(d['wall_h_25'])} | {d['time']} | "
                 f"{d['mem_gb']}G | {d['peak_row_mb']:,} |")
    for k, d in t["tiers"].items():
        L.append(f"| tier {k} | | {', '.join(d['plans'])} | {d['rows']} | {_f(d['runner_core_h'])} | "
                 f"{_f(d['orc_core_h'])} | {_f(d['longest_row_orc_h'], 2)} | {_f(d['wall_h_25'])} | | | |")
    L += ["", "## The grids (every row, made or not)", "",
          "| Grid | Engine | Arms | Seeds | Horizons (years) | Rows | Runner core-h | ORC core-h | GPU-h | Longest row on ORC "
          "(h) | Wall on ORC with 10 / 25 / 50 four-core jobs (h) | Arms without an estimate |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g, d in t["grids"].items():
        w = d["wall_h_with_jobs"]
        L.append(f"| {g} | {d['engine']} | `{d['arms']}` | {d['seeds']} | {', '.join(f'{h:g}' for h in d['horizons'])} | "
                 f"{d['rows']} | "
                 f"{_f(d['runner_core_h'])} | {_f(d['orc_core_h'])} | 0 | {_f(d['longest_row_orc_h'], 2)} | "
                 f"{w['10']} / {w['25']} / {w['50']} | {', '.join(d['arms_without_rows']) or 'none'} |")
    L += ["", "## One row, by arm (runner CPU-hours; * past the measured horizon)", "",
          "| Arm | 1 year | 2 years | 5 years | 10 years | Measured to (years) | Rows | Calibration | Basis | "
          "Plan at ten years (s) | Stripes at ten years | Peak memory (MB) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, d in t["arms"].items():
        cells = []
        for k in ("1y", "2y", "5y", "10y"):
            v = d.get(k)
            cells.append("n/a" if v is None else f"{v['cpu_h']:.3f}{'*' if v['extrapolated'] else ''}")
        L.append(f"| {a} | " + " | ".join(cells) + f" | {d.get('measured_to_years')} | {d.get('n_rows') or ''} | "
                 f"{d.get('calib') if d.get('calib') is not None else ''} | {d.get('source') or ''} | "
                 f"{d.get('cost_per_decision_end_s') or ''} | {_f(d.get('stripes_end'), 0) if d.get('stripes_end') else ''} | "
                 f"{_f(d.get('maxrss_mb'), 0) if d.get('maxrss_mb') else ''} |")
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
