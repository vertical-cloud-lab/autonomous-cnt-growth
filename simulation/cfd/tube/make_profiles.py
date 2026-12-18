"""Assemble simulation/cfd/out/profiles.csv (the hand-off to Run 3, gas chemistry) from the conjugate OpenFOAM tube
runs in tube/out/: one block per recipe, flow and set point, on a common 2 mm grid along the tube axis.

The baseline furnace wall profile is MTI's chart shape (literature/mti_profile_digitized.csv) with g_cap 0.5; the
medium mesh is used for every case (coarse and medium agree within 0.05 K at the tube outlet; the fine run of the
1200 sccm, 750 C case stopped at an enthalpy residual of 7e-7 and is 1.4 K lower there). Usage: python make_profiles.py [--version 1]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geometry as G  # noqa: E402

RU = 8.314462618
P0 = 101325.0
RANK = {"medium": 3, "fine": 2, "coarse": 1}   # medium: mesh- and iteration-converged (README section 6)
COLS = ["case", "composition", "Q_sccm_0C_1atm", "T_preheat_set_C", "mesh", "x_mm", "zone", "T_wall_K",
        "T_quartz_outer_K", "T_centerline_K", "T_bulk_K", "u_centerline_m_s", "u_mean_m_s",
        "t_bulk_from_inlet_s", "t_centerline_from_inlet_s", "age_bulk_s", "rho_bulk_kg_m3"]


def zone_of(x):
    for nm, a, b in G.zones():
        if a - 1e-9 <= x <= b + 1e-9:
            return nm
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="1")
    ap.add_argument("--out", default=str(HERE.parent / "out" / "profiles.csv"))
    a = ap.parse_args()
    best = {}
    for j in sorted((HERE / "out").glob("run_*.json")):
        d = json.loads(j.read_text())
        if d.get("shape") != "chart" or abs(d.get("g_cap", 0.5) - 0.5) > 1e-9 or d.get("tag"):
            continue
        key = (d["case"], d["q_sccm"], d["t_set_C"])
        if key not in best or RANK[d["mesh"]] > RANK[best[key]["mesh"]]:
            best[key] = d
    grid = np.arange(G.X_TUBE_START, G.X_TUBE_END + 1e-9, 2.0)
    grid[-1] = G.X_TUBE_END
    rows = []
    for key in sorted(best, key=lambda k: (k[0], -k[1], k[2])):
        d = best[key]
        p = HERE / "out" / f"profile_{d['name']}.csv"
        arr = np.genfromtxt(p, delimiter=",", names=True)
        x = arr["x_mm"]
        f = {n: np.interp(grid, x, arr[n]) for n in arr.dtype.names if n != "x_mm"}
        # times from the inlet start at the first cell center; extend linearly to the inlet face
        rho = P0 * d["props"]["W"] * 1e-3 / (RU * f["T_bulk_K"])
        nm = re.sub(r"-(fine|medium|coarse)$", "", d["name"])
        for i, xx in enumerate(grid):
            rows.append([nm, d["case"], f"{d['q_sccm']:g}", f"{d['t_set_C']:g}", d["mesh"], f"{xx:.3f}", zone_of(xx),
                         f"{f['T_quartz_inner_K'][i]:.2f}", f"{f['T_quartz_outer_K'][i]:.2f}",
                         f"{f['T_centerline_K'][i]:.2f}", f"{f['T_bulk_K'][i]:.2f}",
                         f"{f['u_centerline_m_s'][i]:.5g}", f"{f['u_mean_m_s'][i]:.5g}",
                         f"{f['t_bulk_s'][i]:.5g}", f"{f['t_centerline_s'][i]:.5g}", f"{f['age_bulk_s'][i]:.5g}",
                         f"{rho[i]:.5g}"])
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    comps = sorted({(d["case"], json.dumps(d["props"]["X"])) for d in best.values()})
    head = (f"# Run 2 (reactor CFD) gas-path profiles, VERSION {a.version} ({stamp}): conjugate axisymmetric OpenFOAM 14 "
            "model of the quartz preheat tube (simulation/cfd/tube/tube_cht.py: laminar buoyancy-free gas, quartz wall, "
            "furnace wall temperature from MTI's published profile shape scaled to the set point, outside air and "
            "fittings by convection and radiation), frozen composition, 1 atm. x_mm: growth-model frame, origin at "
            "the cell center, +x downstream; tube inlet x=-782, heated zone -573.6 to -373.6, tube outlet (gas enters "
            "the cell) x=-32. T_wall_K: quartz inner surface; T_bulk_K: mixing-cup; u_mean: mass-flux mean; "
            "t_*_from_inlet_s: integral of dx/u (plug flow at the mean or centerline speed); age_bulk_s: mean age "
            "of the gas (OpenFOAM age function, with diffusion), flux-weighted. sccm at 0 C and 1 atm. "
            "Medium mesh (1 mm x 20 radial cells), mesh-converged within 0.1 K in the furnace and 0.05 K at the outlet. "
            "Uncertainty is dominated by the furnace wall profile beyond MTI's chart: up to 47 K in the bulk gas at the "
            "heated-zone ends and 90 K at the end caps, 3 K at the zone center, 1 K at the tube outlet (README section 6). "
            "Compositions (mole fractions): "
            + "; ".join(f"{c} {x}" for c, x in comps).replace(",", " ") + "\n")
    out = Path(a.out)
    with open(out, "w", newline="") as fh:
        fh.write(head)
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(rows)
    print(f"wrote {out} ({len(rows)} rows, {len(best)} cases): " + ", ".join(
        f"{k[0]}-{k[1]:g}@{k[2]:g}({best[k]['mesh']})" for k in sorted(best)))


if __name__ == "__main__":
    main()
