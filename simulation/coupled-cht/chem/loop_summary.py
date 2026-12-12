#!/usr/bin/env python3
"""Summarize the Cantera-in-the-loop iterations of one case: what the chemistry's heat does to the temperatures.

    python chem/loop_summary.py [case]          default byua_950_pre; writes out/chem/<case>_loop.csv and .json

Iteration k: the CHT solution (out/chem/loop/<case>_it<k>_cht.json, copied from cht/post.py's output) and the
chemistry evaluated on its gas temperatures (out/chem/<case>_it<k+1>.json from chem/loop.py). Iteration 0 has no
chemical heat in the energy equation; iterations 1 and 2 carry the heat from the chemistry on the previous one.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "byua_950_pre"
    chem_dir, loop_dir = ROOT / "out" / "chem", ROOT / "out" / "chem" / "loop"
    rows = []
    for k in range(5):
        f = loop_dir / f"{case}_it{k}_cht.json"
        if not f.exists():
            break
        d = json.loads(f.read_text())
        ct = d["coupon_top"]
        row = dict(iteration=k, heat_from_chemistry_in_energy_eq="no" if k == 0 else "yes",
                   heater_W=d["heater_W"], coupon_center_C=ct["center_C"], coupon_range_K=ct["range_K"],
                   zone5_mm=d["uniform_zone_coupon"]["square_pm5K_mm"])
        cf = chem_dir / f"{case}_it{k + 1}.json"
        if cf.exists():
            c = json.loads(cf.read_text())
            cs = c["carbon_species_ppm"]
            row.update(chemical_heat_W=c["chemical_heat_W"], tube_residence_s=c["tube_residence_s"],
                       cell_residence_s=c["cell_residence_s"], volume_above_700C_mL=round(c["volume_above_700C_L"] * 1e3, 1),
                       c2h2_ppm=cs.get("C2H2", 0.0), c4h4_ppm=cs.get("C4H4", 0.0), ch4_ppm=cs.get("CH4", 0.0),
                       c2h6_ppm=cs.get("C2H6", 0.0),
                       alkyne_C_ppm=round(2 * cs.get("C2H2", 0.0) + 4 * cs.get("C4H4", 0.0) + 4 * cs.get("C4H2", 0.0), 1))
        rows.append(row)
    if not rows:
        raise SystemExit(f"no loop iterations for {case} in {loop_dir}")
    fields = sorted({k for r in rows for k in r}, key=lambda s: list(rows[-1]).index(s) if s in rows[-1] else 99)
    with open(chem_dir / f"{case}_loop.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    first, last = rows[0], rows[-1]
    change = {k: round(last[k] - first[k], 3) for k in ("heater_W", "coupon_center_C", "coupon_range_K") if k in last}
    res = dict(case=case, iterations=rows, change_first_to_last=change)
    (chem_dir / f"{case}_loop.json").write_text(json.dumps(res, indent=1) + "\n")
    for r in rows:
        print(r)
    print("change, first to last:", change)


if __name__ == "__main__":
    main()
