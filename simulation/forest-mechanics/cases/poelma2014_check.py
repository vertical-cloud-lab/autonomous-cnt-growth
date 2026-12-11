"""Check against Poelma et al. 2014 (Run 10's digitized Fig. 2b): does pillar force scale with area?

The sizing (cases/sizing.py) turns stresses into forces with F = sigma A, which assumes the collapse
stress of a forest does not depend on the size of the pillar or punch. Poelma et al. compressed six
as-grown LPCVD pillars 100 um tall and 60-150 um in diameter with a 150 um flat punch (Adv. Funct.
Mater. 24, 5737 (2014), doi:10.1002/adfm.201400693; data vector-extracted by Run 10 from the open
accepted manuscript, simulation/validation-data/forest-mechanics/). Not a model run: a check of the
area scaling and of the class spread used in the sizing. Writes out/poelma2014/check.json.
Run from simulation/forest-mechanics: python cases/poelma2014_check.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
SRC = REPO / "simulation" / "validation-data" / "forest-mechanics" / "poelma2014_fig2b_pillar_force_displacement.csv"
OUT = ROOT / "out" / "poelma2014"
OUT.mkdir(parents=True, exist_ok=True)
H = 100e-6


def main():
    df = pd.read_csv(SRC, comment="#")
    rows = []
    for curve, g in df.groupby("curve", sort=False):
        D = float(g["pillar_diameter_um"].iloc[0]) * 1e-6
        A = np.pi * D ** 2 / 4
        ld = g[g["segment"] == "load1"]
        k = int(np.argmax(ld["force_mN"].values))
        Fp, dp = float(ld["force_mN"].values[k]) * 1e-3, float(ld["displacement_um"].values[k]) * 1e-6
        sel = (ld["displacement_um"].values > 0.2) & (ld["displacement_um"].values < 0.5 * dp * 1e6)
        slope = np.polyfit(ld["displacement_um"].values[sel] * 1e-6, ld["force_mN"].values[sel] * 1e-3, 1)[0] if sel.sum() > 3 else np.nan
        rows.append({"curve": curve, "diameter_um": D * 1e6, "peak_force_mN": Fp * 1e3, "peak_disp_um": dp * 1e6,
                     "peak_stress_MPa": Fp / A / 1e6, "peak_strain": dp / H,
                     "loading_modulus_MPa": float(slope * H / A / 1e6) if np.isfinite(slope) else None})
    st = np.array([r["peak_stress_MPa"] for r in rows])
    out = {"source": str(SRC.relative_to(REPO)), "pillars": rows,
           "peak_stress_MPa_mean": float(st.mean()), "peak_stress_cv": float(st.std(ddof=1) / st.mean()),
           "peak_force_vs_area_exponent": float(np.polyfit(np.log([r["diameter_um"] for r in rows]),
                                                           np.log([r["peak_force_mN"] for r in rows]), 1)[0] / 2),
           "class_L_peak_MPa": json.loads((ROOT / "out" / "calibration" / "L.json").read_text())["final_run"]["peak_Pa"] / 1e6}
    (OUT / "check.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
