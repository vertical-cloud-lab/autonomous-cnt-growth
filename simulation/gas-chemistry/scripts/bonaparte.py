"""What water did Bonaparte's O2 series deliver? (MIT SB thesis 2009, hdl:1721.1/57675)

Bonaparte added 1 % O2 in Ar to C2H4/H2/Ar = 250/800/400 sccm (about 1450 sccm) ahead of two preheat zones
at 770 C in Nessim's 22 mm three-zone furnace, sample zone at 475 C, and found the tallest forests at
5 sccm of the O2/Ar mix. The thesis estimated about 70 ppm water there, assuming the O2 burns
completely to water; water was not measured. Here the same CRECK plug-flow model as validation V3
(same furnace; zone lengths 15 and 30 cm bracket the unstated length) gives the water and CO reaching
the sample zone.

    python simulation/gas-chemistry/scripts/bonaparte.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import mechanisms as M
import pfr
import species as S
from validate import smooth_plateau

OUT = Path(__file__).resolve().parent.parent / "out"


def main():
    m = pfr.Model(M.yaml_path("creck"))
    ar = "AR" if "AR" in m.gas.species_names else "Ar"
    area, d = math.pi / 4 * 0.022 ** 2, 0.022
    rows = []
    for Lz in (15.0, 30.0):
        Lmm = Lz * 10.0
        s_in, s_end = 100.0, 100.0 + 3 * Lmm
        def wf(s, T=770.0, Lmm=Lmm, s_in=s_in, s_end=s_end):
            if s < s_in:
                return smooth_plateau(s, s_in, s_in, 50.0, T)
            if s <= s_in + 2 * Lmm:
                return T
            if s <= s_end:
                u = min(max((s - (s_in + 2 * Lmm)) / 30.0, 0.0), 1.0)
                return T + (475.0 - T) * u * u * (3 - 2 * u)
            return smooth_plateau(s, s_end, s_end, 50.0, 475.0)
        for x in (0.0, 2.0, 5.0, 10.0, 30.0):
            feed = {"C2H4": 250.0, "H2": 800.0, ar: 400.0 - 0.01 * x, "O2": 0.01 * x}
            feed = {k: v for k, v in feed.items() if v > 0}
            sccm = sum(feed.values())
            # sample position: middle of zone 3
            tr, _ = m.tube(feed, sccm, wf, nu=3.66, ds_mm=2.0, s0=0.0, s1=s_in + 2.5 * Lmm, area_m2=area, d_m=d,
                           record_mm=10.0)
            X = tr.X[-1]
            o2_feed = 1e6 * 0.01 * x / sccm
            row = {"zones_cm": Lz, "ArO2_sccm": x, "O2_ppm_feed": o2_feed, "H2O_if_complete_ppm": 2 * o2_feed}
            for k in ("H2O", "CO", "CO2", "O2", "CH2O", "CH4", "C2H2", "C6H6"):
                row[f"{k}_ppm"] = 1e6 * S.value(m.gas, "creck", X, k)
            rows.append(row)
            print(f"zones {Lz:g} cm, Ar/O2 {x:g} sccm (O2 {o2_feed:.0f} ppm): H2O {row['H2O_ppm']:.1f} ppm "
                  f"(complete: {2 * o2_feed:.0f}), CO {row['CO_ppm']:.1f}, O2 left {row['O2_ppm']:.1f}, CH2O {row['CH2O_ppm']:.1f}")
    with open(OUT / "bonaparte_o2.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
