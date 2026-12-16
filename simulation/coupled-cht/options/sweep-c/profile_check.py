#!/usr/bin/env python3
"""How much the agent-proposed furnace wall profile matters on the gas side.

Both furnaces' wall profiles are agent-proposed (`../c_gas1d.py`): flat at the set point over the 200 mm heated
length, then a cos^2 fall to room temperature at the body's end. No measured profile of the MTI OTF-1200X family was
found. This script reruns the 1D tube model and CRECK (`run1d.run_case`) at six settings with each furnace's flat
zone ending 50 mm sooner or 50 mm later on each side (the body's end fixed, so the fall is steeper or gentler), and
carries each gas to growth at the case's coupon temperature (both links, best-fit constants, `growth.predict`).

The coupon's own offset from the set point comes from the 3D model (what it sees of the cooler vestibules and the
slots), so it is held at each case's value: this bracket is the gas's time at temperature and what that does to the
chemistry and the predicted height, not the coupon's temperature.

    TWIN_ROOT=... python options/sweep-c/profile_check.py          # writes out/profile_check.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import run1d as R1  # noqa: E402
import c_gas1d as G1  # noqa: E402

CASES = ("Tf750_Q1200_r1.4_d0.00none_w0_poff", "Tf750_Q1200_r1.4_d0.00none_w0_p750",
         "Tf750_Q300_r1.4_d0.00none_w0_poff", "Tf750_Q1500_r1.4_d0.00none_w0_poff",
         "Tf750_Q2000_r1.4_d0.00none_w0_poff", "Tf800_Q1200_r1.4_d0.00none_w0_poff")
SHIFTS = {"modeled": 0.0, "flat zone 50 mm shorter each side": -50.0, "flat zone 50 mm longer each side": 50.0}
_BASE = G1.furnace_profile


def shifted(d_mm: float):
    def profile(x_mm, xc, heated, body, t_set_K):
        return _BASE(x_mm, xc, heated + 2.0 * d_mm, body, t_set_K)
    return profile


def main() -> int:
    import growth as GR
    design = {r["name"]: r for r in R1.read_design(C.HERE / "doe" / "runner_1d.csv")}
    base = pd.read_csv(C.OUT / "cases_runner_1d.csv").set_index("name")
    raw = C.OUT / "1d" / "profile_check_1d.csv"         # the 1D rows (about 6 min); delete it to rerun them
    if raw.exists():
        df = pd.read_csv(raw)
    else:
        rows = []
        for label, d in SHIFTS.items():
            G1.furnace_profile = shifted(d)
            for name in CASES:
                row, _ = R1.run_case(dict(design[name]))
                row.update(profile=label, shift_mm=d)
                rows.append(row)
                print(f"{label[:28]:28s} {name[:22]:22s} above 700 C {row['time_above_700C_before_coupon_s']:5.2f} s"
                      f"  C2H4 left {100 * row['cshare_C2H4']:5.1f} %  tar {100 * row['cshare_tar']:5.2f} %", flush=True)
        G1.furnace_profile = _BASE
        df = pd.DataFrame(rows)
        df.to_csv(raw, index=False, float_format="%.6g")
    df["T_coupon_C"] = base.loc[df["name"], "T_coupon_C"].values
    g, _ = GR.predict(df, df["T_coupon_C"].values, n_draws=2)     # draw 0 is the best fit; only it is used
    df["H_term_species_um"] = g["H_term_M2_nominal"].values
    df["H_term_twin_law_um"] = g["H_term_M1_nominal"].values
    df["v0_species_um_min"] = g["v0_M2_nominal"].values
    ref = df[df.shift_mm == 0.0].set_index("name")
    for k in ("H_term_species_um", "H_term_twin_law_um", "time_above_700C_before_coupon_s"):
        df[f"{k}_vs_modeled"] = df[k].values / ref.loc[df["name"], k].values
    keep = ["profile", "shift_mm", "name", "Q_sccm", "Tf_C", "Tp_C", "T_coupon_C", "time_above_700C_before_coupon_s",
            "cshare_C2H4", "x_C2H2_ppm", "x_C6H6_ppm", "cshare_tar", "seal_inlet_C", "seal_outlet_C",
            "heat_to_tube_growth_W", "v0_species_um_min", "H_term_species_um", "H_term_twin_law_um",
            "H_term_species_um_vs_modeled", "H_term_twin_law_um_vs_modeled", "time_above_700C_before_coupon_s_vs_modeled"]
    df[keep].to_csv(C.OUT / "profile_check.csv", index=False, float_format="%.5g")
    print(df[["profile", "name", "time_above_700C_before_coupon_s", "cshare_C2H4", "cshare_tar", "H_term_species_um",
              "H_term_twin_law_um"]].round(3).to_string())
    print("wrote out/profile_check.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
