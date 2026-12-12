#!/usr/bin/env python3
"""Mesh study: one case (BYU recipe A, 950 C set point, bare coupon) on the coarse and the medium mesh.

    python cht/mesh_study.py [coarse_case] [medium_case]     writes out/mesh_study.csv and out/mesh_study.json

Two meshes give the difference and Roache's grid convergence index for a two-grid study (safety factor 3),
assuming second order: GCI = 3 |f_medium - f_coarse| / (r^2 - 1), with r = (N_medium / N_coarse)^(1/3). The GCI is
an uncertainty band on the medium-mesh value; ORC's mesh study (orc/) adds a third mesh and the observed order.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))


def cells(case: Path) -> int:
    n = 0
    for owner in case.glob("constant/*/polyMesh/owner"):
        head = owner.open("rb").read(2000).decode("latin-1")
        m = re.search(r"nCells:\s*(\d+)", head)
        n += int(m.group(1)) if m else 0
    return n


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


def main():
    coarse = sys.argv[1] if len(sys.argv) > 1 else "byua_950_coarse_bare"
    medium = sys.argv[2] if len(sys.argv) > 2 else "byua_950_medium_bare"
    dc = json.loads((ROOT / "out" / "cht" / f"{coarse}.json").read_text())
    dm = json.loads((ROOT / "out" / "cht" / f"{medium}.json").read_text())
    nc, nm = cells(RUNS / coarse), cells(RUNS / medium)
    r = (nm / nc) ** (1 / 3)
    rows = []
    qc, qm = quantities(dc), quantities(dm)
    for k in qc:
        diff = qm[k] - qc[k]
        rows.append(dict(quantity=k, coarse=round(qc[k], 2), medium=round(qm[k], 2), difference=round(diff, 2),
                         gci=round(3 * abs(diff) / (r ** 2 - 1), 2)))
    out = ROOT / "out"
    with open(out / "mesh_study.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    res = dict(coarse=dict(case=coarse, cells=nc, iterations=dc["time"],
                           last_200_it_change_K=dc["convergence"]["change_last_200_it_K"]),
               medium=dict(case=medium, cells=nm, iterations=dm["time"],
                           last_200_it_change_K=dm["convergence"]["change_last_200_it_K"]),
               refinement_ratio=round(r, 3), gci_note="3 |difference| / (r^2 - 1), second order assumed",
               rows=rows)
    (out / "mesh_study.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"coarse {nc} cells, medium {nm} cells, r = {r:.3f}")
    for row in rows:
        print(f"  {row['quantity']:32s} {row['coarse']:9.2f} {row['medium']:9.2f} {row['difference']:+8.2f}  GCI {row['gci']:.2f}")


if __name__ == "__main__":
    main()
