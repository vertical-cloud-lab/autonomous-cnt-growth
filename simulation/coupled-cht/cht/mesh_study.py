#!/usr/bin/env python3
"""Mesh study: one case (BYU recipe A, 950 C set point, bare coupon) on two or three mesh levels.

    python cht/mesh_study.py [case_coarsest ... case_finest]     writes out/mesh_study.csv and out/mesh_study.json

Cases are named coarsest first. The default is the extra-coarse, coarse and medium meshes.

- Three meshes: Celik et al. (2008, J. Fluids Eng. 130:078001) procedure. It gives the observed order p from the
  three values (fixed-point iteration), the extrapolated value, and the fine-grid convergence index
  GCI = 1.25 |f_fine - f_mid| / (r^p - 1), reported in the quantity's own unit. When the three values don't converge
  monotonically (oscillating, two equal, or the change growing with refinement), it falls back to the two-grid index
  below on the two finest meshes and says so. The observed
  order is capped at 2 (the scheme's formal order) inside the index, so a lucky high order can't shrink the band.
- Two meshes: Roache's two-grid index, GCI = 3 |f_fine - f_coarse| / (r^2 - 1), second order assumed.

r = (N_fine / N_coarse)^(1/3) for each pair, from the cell counts in each region's polyMesh/owner header.
"""
from __future__ import annotations

import csv
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
DEFAULT = ["byua_950_xcoarse_bare", "byua_950_coarse_bare", "byua_950_medium_bare3"]


def cells(case: Path) -> int:
    n = 0
    for owner in case.glob("constant/*/polyMesh/owner"):
        head = owner.open("rb").read(2000).decode("latin-1")
        m = re.search(r"nCells:\s*(\d+)", head)
        n += int(m.group(1)) if m else 0
    return n


def level(case: str) -> str:
    for lev in ("xcoarse", "coarse", "medium", "fine"):
        if f"_{lev}" in case:
            return lev
    return case


def quantities(d: dict) -> dict:
    ct, uz, parts = d["coupon_top"], d["uniform_zone_coupon"], d["parts"]
    return {
        "heater power, W": d["heater_W"],
        "coupon center, C": ct["center_C"],
        "coupon coldest, C": ct["min_C"],
        "coupon hottest, C": ct["max_C"],
        "coupon coldest to hottest, K": ct["range_K"],
        "square within +-5 K, mm": uz["square_pm5K_mm"],
        "square within +-10 K, mm": uz["square_pm10K_mm"],
        "viewport glass hottest, C": parts["VP_GLASS"]["max_C"],
        "PEEK connector hottest, C": parts["CONNECTOR"]["max_C"],
        "hotter KF ring, C": max(parts["IN_KFRING"]["max_C"], parts["EX_KFRING"]["max_C"]),
    }


def two_grid(f_c: float, f_f: float, r: float) -> dict:
    return dict(method="two-grid, p = 2 assumed, Fs = 3", order=None, extrapolated=None,
                gci=round(3 * abs(f_f - f_c) / (r ** 2 - 1), 2))


def celik(f3: float, f2: float, f1: float, r21: float, r32: float) -> dict:
    """f3 coarsest, f1 finest. Returns the observed order, the extrapolated value and the fine-grid index."""
    e32, e21 = f3 - f2, f2 - f1
    if e21 == 0 and e32 == 0:
        return dict(method="no change on any mesh", order=None, extrapolated=f1, gci=0.0)
    if e21 == 0 or e32 == 0 or e32 / e21 < 0 or abs(e21) > abs(e32):
        why = ("equal values" if 0 in (e21, e32) else "sign change" if e32 / e21 < 0
               else "change grows with refinement")
        out = two_grid(f2, f1, r21)
        out["method"] = f"not converging monotonically ({why}): two-grid, p = 2 assumed, Fs = 3"
        return out
    s = 1.0
    p = 2.0
    for _ in range(200):
        q = math.log((r21 ** p - s) / (r32 ** p - s))
        p_new = abs(math.log(abs(e32 / e21)) + q) / math.log(r21)
        if abs(p_new - p) < 1e-8:
            p = p_new
            break
        p = p_new
    ext = (r21 ** p * f1 - f2) / (r21 ** p - 1)
    p_gci = min(p, 2.0)
    return dict(method="Celik 2008, three grids, monotone", order=round(p, 2), extrapolated=round(ext, 2),
                gci=round(1.25 * abs(e21) / (r21 ** p_gci - 1), 2))


def main():
    names = sys.argv[1:] or DEFAULT
    if len(names) not in (2, 3):
        sys.exit("give two or three cases, coarsest first")
    data = [json.loads((ROOT / "out" / "cht" / f"{n}.json").read_text()) for n in names]
    ncell = [cells(RUNS / n) for n in names]
    labs = [level(n) for n in names]
    ratios = [round((ncell[i + 1] / ncell[i]) ** (1 / 3), 3) for i in range(len(names) - 1)]
    qs = [quantities(d) for d in data]
    rows = []
    for k in qs[0]:
        vals = [q[k] for q in qs]
        row = {"quantity": k}
        row.update({labs[i]: round(v, 2) for i, v in enumerate(vals)})
        row["finest_minus_next"] = round(vals[-1] - vals[-2], 2)
        if len(vals) == 3:
            est = celik(vals[0], vals[1], vals[2], ratios[1], ratios[0])
        else:
            est = two_grid(vals[0], vals[1], ratios[0])
        row.update(observed_order=est["order"], extrapolated=est["extrapolated"], gci_finest=est["gci"],
                   method=est["method"])
        rows.append(row)
    out = ROOT / "out"
    with open(out / "mesh_study.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    res = dict(meshes=[dict(level=labs[i], case=n, cells=ncell[i], iterations=data[i]["time"],
                            last_200_it_change_K=data[i]["convergence"]["change_last_200_it_K"])
                       for i, n in enumerate(names)],
               refinement_ratios=ratios,
               gci_note=("index on the finest mesh's value, in the quantity's unit: Celik 2008 with three meshes "
                         "(observed order capped at 2), else 3 |difference| / (r^2 - 1)"),
               rows=rows)
    (out / "mesh_study.json").write_text(json.dumps(res, indent=1) + "\n")
    print("  ".join(f"{labs[i]} {ncell[i]} cells" for i in range(len(names))), " r =", ratios)
    for row in rows:
        vals = "  ".join(f"{row[l]:9.2f}" for l in labs)
        print(f"  {row['quantity']:30s} {vals}  p={row['observed_order']}  ext={row['extrapolated']}  "
              f"GCI {row['gci_finest']}  ({row['method']})")


if __name__ == "__main__":
    main()
