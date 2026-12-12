#!/usr/bin/env python3
"""Design of experiments over the tuning variables, for the coupled 3D CHT model.

Seven factors, two levels each:
  A  heater set point          850 / 950 C
  B  total flow                600 / 1200 sccm
  C  C2H4 mole fraction        0.20 / 0.58   (BYU recipe A is 700 of 1200 sccm, 0.583)
  D  He mole fraction          0 / 0.30
  E  Ar share of the rest      0 / 0.50      (the rest, after C2H4, He and water, is H2 and Ar)
  F  water                     0 / 500 ppm
  G  preheat                   off (gas enters at 315 K) / on (gas enters at 1000 K, the MTI tube furnace near 750 C)

runner: the 2^(7-4) resolution III fraction (8 runs, generators D = AB, E = AC, F = BC, G = ABC) plus the BYU recipe A
baseline, each restarted from the converged baseline, on the coarse mesh. Main effects only (each effect averages
4 runs against 4); interactions are aliased with them.
orc: a 64-run space-filling design (scrambled Sobol, scipy.stats.qmc) over the same ranges, on the coarse mesh (the
medium if the ORC mesh study says the coarse one is not enough), from which a quadratic response surface with its
own error estimate can be fitted (orc/README.md).

    python doe/design.py            # writes doe/runner_design.csv and doe/orc_design.csv
"""
from __future__ import annotations

import csv
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEVELS = {"T_set_C": (850.0, 950.0), "sccm": (600.0, 1200.0), "x_C2H4": (0.20, 0.58), "x_He": (0.0, 0.30),
          "ar_share": (0.0, 0.50), "h2o_ppm": (0.0, 500.0), "T_inlet": (315.0, 1000.0)}
NAMES = list(LEVELS)


def mixture(x_c2h4, x_he, ar_share, h2o_ppm):
    xw = h2o_ppm * 1e-6
    rest = 1.0 - x_c2h4 - x_he - xw
    X = {"C2H4": x_c2h4, "HE": x_he, "AR": rest * ar_share, "H2": rest * (1 - ar_share), "H2O": xw}
    return {k: round(v, 6) for k, v in X.items() if v > 0}


def spec_of(row: dict, name: str):
    X = mixture(row["x_C2H4"], row["x_He"], row["ar_share"], row["h2o_ppm"])
    return {"name": name, "mesh": "coarse_bare", "gas": X, "sccm": row["sccm"], "T_set_C": row["T_set_C"],
            "T_inlet": row["T_inlet"], "iters": 1000, "writeInterval": 500, "init_from": "byua_950_coarse_bare"}


def runner_design():
    rows = []
    for a, b, c in itertools.product((-1, 1), repeat=3):
        coded = dict(zip("ABCDEFG", (a, b, c, a * b, a * c, b * c, a * b * c)))
        row = {n: LEVELS[n][0] if coded[k] < 0 else LEVELS[n][1] for n, k in zip(NAMES, "ABCDEFG")}
        rows.append(dict(coded=coded, **row))
    return rows


def orc_design(n=64, seed=7):
    from scipy.stats import qmc
    s = qmc.Sobol(d=len(NAMES), scramble=True, seed=seed).random(n)
    rows = []
    for u in s:
        rows.append({k: round(LEVELS[k][0] + ui * (LEVELS[k][1] - LEVELS[k][0]), 4) for k, ui in zip(NAMES, u)})
    return rows


def main():
    rr = runner_design()
    with open(HERE / "runner_design.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["run"] + list("ABCDEFG") + NAMES + ["gas"])
        for i, r in enumerate(rr, 1):
            w.writerow([f"doe{i:02d}"] + [r["coded"][k] for k in "ABCDEFG"] + [r[n] for n in NAMES]
                       + [json.dumps(mixture(r["x_C2H4"], r["x_He"], r["ar_share"], r["h2o_ppm"]))])
    orc = orc_design()
    with open(HERE / "orc_design.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["run"] + NAMES + ["gas"])
        for i, r in enumerate(orc, 1):
            w.writerow([f"orc{i:03d}"] + [r[n] for n in NAMES]
                       + [json.dumps(mixture(r["x_C2H4"], r["x_He"], r["ar_share"], r["h2o_ppm"]))])
    specs = [spec_of(r, f"doe{i:02d}") for i, r in enumerate(rr, 1)]
    (HERE / "runner_specs.json").write_text(json.dumps(specs, indent=1) + "\n")
    print(len(rr), "runner runs;", len(orc), "ORC runs")


if __name__ == "__main__":
    main()
