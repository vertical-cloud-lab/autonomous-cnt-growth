#!/usr/bin/env python3
"""Settled temperatures of slow parts from a steady case saved at several iterations.

    python cht/settling.py <name> <post json at iteration n1> <... n2> <... n3> [...]

Fits T(n) = T_settled - A exp(-n / tau) to each part's hottest cell (from cht/post.py's "parts") and writes
out/seals/<name>_settling.json. With the preheater on, the inlet hardware warms with a settling constant near
1,000 iterations while the coupon settles within a few hundred, so a case stopped at 1,500 iterations reads the inlet
seals 40 to 50 K low. Needs at least three saved iterations; four or more give a check on the fit (rms).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

ROOT = Path(__file__).resolve().parents[1]
PARTS = ("IN_COUPLING", "IN_KFRING", "IN_ADAPTER", "QUARTZ_TUBE", "VP_GLASS", "VP_FLANGE", "EX_TEE", "EX_KFRING",
         "PEEK", "CROSS")


def main(name: str, files: list[str]) -> dict:
    data = sorted((json.loads(Path(f).read_text()) for f in files), key=lambda d: float(d["time"]))
    n = np.array([float(d["time"]) for d in data])
    out = dict(case=name, iterations=n.tolist(), sources=[str(Path(f)) for f in files],
               model="T(n) = T_settled - A exp(-n / tau), least squares over the saved iterations", parts={})
    for part in PARTS:
        key = next((k for k in data[-1]["parts"] if k.upper() == part), None)
        if key is None or any(key not in d["parts"] for d in data):
            continue
        T = np.array([d["parts"][key]["max_C"] for d in data])

        def f(x, ts, a, tau):
            return ts - a * np.exp(-x / tau)
        try:
            p, _ = curve_fit(f, n, T, p0=(T[-1] + 5.0, 200.0, 1000.0), maxfev=20000)
            res = T - f(n, *p)
            rec = dict(hottest_C=T.tolist(), settled_C=round(float(p[0]), 1), tau_iterations=round(float(p[2])),
                       fit_rms_K=round(float(np.sqrt(np.mean(res ** 2))), 2),
                       still_to_rise_K=round(float(p[0] - T[-1]), 1))
            if p[2] > n[-1] - n[0]:   # the curve has barely bent inside the data: its end point is a guess
                rec.update(settled_C=None, still_to_rise_K=None,
                           note=f"still changing {T[-1] - T[-2]:+.1f} K over the last {n[-1] - n[-2]:.0f} iterations; "
                                f"the fit's settling constant ({p[2]:.0f}) exceeds the saved span "
                                f"({n[-1] - n[0]:.0f}), so no settled value")
            out["parts"][key] = rec
        except RuntimeError as e:   # no fit (for example a part that barely moves): keep the readings
            out["parts"][key] = dict(hottest_C=T.tolist(), fit_error=str(e))
    dest = ROOT / "out" / "seals" / f"{name}_settling.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=1) + "\n")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    r = main(sys.argv[1], sys.argv[2:])
    for k, v in r["parts"].items():
        print(f"{k:12s} {v.get('hottest_C')} -> {v.get('settled_C')} C (tau {v.get('tau_iterations')}, rms {v.get('fit_rms_K')})")
