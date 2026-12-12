"""Sizing the full grid from measured rows: CPU-hours, GPU-hours and wall time on ORC and on GitHub's runners.

    python -m twin.bench size          # writes twin/out/bench/sizing.md and sizing.json from the committed rows

**The model.** A row's cost is its decisions' cost. For the campaign70 engine every decision refits nothing but the
sparse GP's posterior (hyperparameters on a doubling schedule, capped at 400 points), scores 512 to 1,280 candidates
and updates the recommendation over every tested stripe; the schedule (simulation/campaign/engine.py ``schedule``)
gives 80 decisions of 7 runs, 90 of 16, 87 of 112 to two years and then 26 a year of 224. So the cost of the years
after the last measured one is taken as linear in time at the slope of the last measured year (the per-decision cost
grows slowly with the data, and the decisions per year fall after year two; both are visible in the measured
checkpoint times). Where a row of the arm was run to ten years, that row's own checkpoint times are used and nothing
is extrapolated.
"""
from __future__ import annotations

import json
import math

YEAR_RUNS = 5854


def _arm_curve(engine: str, arm: str):
    """(years, cumulative seconds) points of the arm's longest measured row, averaged over its seeds at each point."""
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


def estimate(c: dict, tm=None) -> float | None:
    """Expected seconds of a row from the arm's measured curve: interpolated inside it, extrapolated linearly at
    the last measured year's slope beyond it."""
    curve, _ = _arm_curve(c["engine"], c["arm"])
    if not curve:
        return None
    y = c["years"]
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


def table() -> dict:
    """Every experiment's left and total core-hours by arm, and the full grid's summary."""
    from twin import bench as B
    out = dict(experiments={}, arms={})
    for name, e in B.EXPERIMENTS.items():
        try:
            cs = B.cfgs_of(name)
        except Exception:
            continue
        secs = [estimate(c) for c in cs]
        known = [s for s in secs if s is not None]
        out["experiments"][name] = dict(engine=e["engine"], rows=len(cs), years=e["years"],
                                        core_h=round(sum(known) / 3600.0, 2) if known else None,
                                        rows_without_estimate=len(cs) - len(known),
                                        longest_row_h=round(max(known) / 3600.0, 3) if known else None)
    return out


def write() -> str:
    from twin import bench as B
    t = table()
    lines = ["# Sizing the CNT twin's grid", "", "Made by `python -m twin.bench size` from the committed rows "
             "(twin/out/bench/runs/). Everything is simulated.", "",
             "| Experiment | Engine | Rows | Years | Core-hours | Longest row (h) | Rows without an estimate |",
             "|---|---|---|---|---|---|---|"]
    for name, e in t["experiments"].items():
        lines.append(f"| {name} | {e['engine']} | {e['rows']} | {e['years']:g} | {e['core_h']} | "
                     f"{e['longest_row_h']} | {e['rows_without_estimate']} |")
    text = "\n".join(lines) + "\n"
    B.OUT.mkdir(parents=True, exist_ok=True)
    (B.OUT / "sizing.md").write_text(text)
    (B.OUT / "sizing.json").write_text(json.dumps(t, indent=1) + "\n")
    return text
