#!/usr/bin/env python3
"""Settled temperatures of option B2's slow parts (the top stage and the cell's flanges), from B2's last two saves
(iterations 2500 and 3000) and its continuation optB2c (started from B2's 3000, saved every 500 iterations).

Fits T(n) = T_settled - A exp(-n / tau) to each part's hottest cell (cht/post.py's "parts"), the model of
cht/settling.py, with n counted from B2's start (the continuation's iteration + 3000).

    python options/b_settling.py      # writes options/out/b/optB2_top950_pre0_settling.json
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cht"))
import post  # noqa: E402
from case import RUNS  # noqa: E402

PARTS = ("TOP_FLANGE", "CONNECTOR_T", "POSTS_T", "PLATE_T", "SHIELD_T", "CLAMP_T", "TOP_REDUCER", "CROSS", "VP_GLASS",
         "VP_FLANGE", "STAGE_FLANGE", "CONNECTOR", "QUARTZ_TUBE", "EX_KFRING", "IN_KFRING", "IN_COUPLING")
RUNS_TIMES = (("optB2_top950_pre0", 0), ("optB2c_top950_pre0", 3000))


def fit(n, T) -> dict:
    """T(n) = T_settled - A exp(-(n - n0) / tau) through the points; no settled value if tau exceeds the span."""
    if len(n) < 3:
        return dict(note="fewer than three saves")

    def f(x, ts, a, tau):
        return ts - a * np.exp(-(x - n[0]) / tau)
    try:
        p, _ = curve_fit(f, n, T, p0=(T[-1] + 5.0, T[-1] + 5.0 - T[0], 1000.0), maxfev=20000)
    except RuntimeError as e:
        return dict(fit_error=str(e))
    res = T - f(n, *p)
    rec = dict(settled_C=round(float(p[0]), 1), tau_iterations=round(float(p[2])),
               fit_rms_K=round(float(np.sqrt(np.mean(res ** 2))), 2), still_to_change_K=round(float(p[0] - T[-1]), 1))
    if p[2] > n[-1] - n[0] or p[2] < 0:
        rec.update(settled_C=None, still_to_change_K=None,
                   note=f"still changing {T[-1] - T[-2]:+.1f} K over the last {n[-1] - n[-2]:.0f} iterations; the "
                        f"fit's settling constant ({p[2]:.0f}) exceeds the saved span, so no settled value")
    return rec


def main() -> dict:
    post.OUT = Path(tempfile.mkdtemp())
    pts = []
    for name, off in RUNS_TIMES:
        case = RUNS / name
        for t in sorted((d.name for d in case.iterdir() if post._is_time(d.name) and float(d.name) > 0
                         and (d / "coupon" / "T").exists()), key=float):
            s = post.summarize(name, t)
            pts.append((float(t) + off, s["parts"], s["coupon_top"]["center_C"] if "coupon_top" in s else None))
    pts.sort(key=lambda p: p[0])
    n = np.array([p[0] for p in pts])
    out = dict(case="optB2_top950_pre0", iterations=n.tolist(),
               model="T(n) = T_settled - A exp(-n / tau), least squares over the saved iterations (cht/settling.py)",
               coupon_center_C=[p[2] for p in pts], parts={})
    cont = n > 3000.0                       # the continuation's saves only (a restart can shift slow parts)
    for part in PARTS:
        if any(part not in p[1] for p in pts):
            continue
        T = np.array([p[1][part]["max_C"] for p in pts])
        rec = dict(hottest_C=[round(float(v), 1) for v in T])
        for key, m in (("all_saves", np.ones(len(n), bool)), ("continuation_only", cont)):
            rec[key] = fit(n[m], T[m])
        out["parts"][part] = rec
    dest = HERE / "out" / "b" / "optB2_top950_pre0_settling.json"
    dest.write_text(json.dumps(out, indent=1) + "\n")
    return out


if __name__ == "__main__":
    for k, v in main()["parts"].items():
        print(k, v["hottest_C"], v["all_saves"].get("settled_C"), v["continuation_only"].get("settled_C"))
