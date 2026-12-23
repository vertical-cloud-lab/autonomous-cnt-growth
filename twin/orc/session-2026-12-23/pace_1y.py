#!/usr/bin/env python3
"""How long the exact-GP one-year rows take on ORC, from the calibration rows' measured pace (issue 84, run 51214969545).

    python twin/orc/session-2026-12-23/pace_1y.py

Reads the per-decision timing ([day, n, wall_s, cumulative cpu_s]) of the two ORC calibration rows fetched on
2026-12-18: qNIPV-w24 to day 200 (calib_gp.slice-orc-calib-gp2-0) and UCB-w24 to day 120 (the 55,846 CPU-s row of
smoke_model.slice-orc-calib-extra-0). Prints each row's cost per simulated day by 10-day block, then the hours to day
365 if the cost per day keeps growing as n^k past the last measured day (n growing at the row's own rate), for a
range of k. Both calibrations ran on m12 (AMD EPYC 7763), as the reruns do, so no CPU factor is applied.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

RUNS = Path(__file__).resolve().parents[2] / "out" / "bench" / "runs"
ROWS = {"qNIPV-w24": ("calib_gp.slice-orc-calib-gp2-0.jsonl", 0), "UCB-w24": ("smoke_model.slice-orc-calib-extra-0.jsonl", 50000)}
KS = (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0)


def timing(fname: str, min_cpu: float) -> np.ndarray:
    for line in (RUNS / fname).read_text().splitlines():
        t = json.loads(line).get("timing", {}).get("decisions")
        if t and t[-1][3] >= min_cpu:
            return np.array(t, float)
    raise SystemExit(f"no row in {fname}")


def main() -> int:
    for arm, (fname, min_cpu) in ROWS.items():
        day, n, _, cpu = timing(fname, min_cpu).T
        print(f"{arm}: {fname}, to day {day[-1]:.0f}, n {n[-1]:.0f}, {cpu[-1]:,.0f} CPU-s")
        for lo in range(100, int(day[-1]) + 1, 10):
            m = np.where((day >= lo) & (day < lo + 10))[0]
            if len(m) > 1:
                i0 = max(m[0] - 1, 0)
                print(f"  days {lo}-{lo + 9}: {(cpu[m[-1]] - cpu[i0]) / (day[m[-1]] - day[i0]):,.0f} CPU-s a day, "
                      f"n {n[m[0]]:.0f}-{n[m[-1]]:.0f}")
        last = day >= day[-1] - 10
        rate = (cpu[-1] - cpu[last][0]) / (day[-1] - day[last][0])          # the last 10 days' cost a day
        grow = (n[-1] - n[last][0]) / (day[-1] - day[last][0])               # data points a day
        d = np.linspace(day[-1], 365.0, 20001)
        nn = n[-1] + grow * (d - day[-1])
        hours = {k: (cpu[-1] + np.trapezoid(rate * (nn / n[-1]) ** k, d)) / 3600 for k in KS}
        print(f"  past day {day[-1]:.0f}: {rate:,.0f} CPU-s a day, n growing {grow:.1f} a day; hours to day 365 "
              "if the cost a day grows as n^k: " + ", ".join(f"k={k}: {h:,.0f} h" for k, h in hours.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
