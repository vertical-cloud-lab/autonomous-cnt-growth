#!/usr/bin/env python3
"""Post-process an option B case (the cell heated from both sides; cht/case.py on a mesh built with
geometry.build(top_heater=...)): cht/post.py's summary (coupon map, uniform zones, both heaters' power, every part's
temperature), plus the gas between the heaters, the viewport glass and its stress estimate, and the top flange's and
seals' temperatures against option A's 15 mm coupon case (out/cht/byua_950_sub15.json).

Viewport stress (stated method): the single OpenFOAM model's glass temperatures are its own, one-way; the README's
viewport section found the glass's peak tension proportional to its hot-to-cold difference (0.19 MPa per K in the
two-way model) and that the single model's 24-direction radiation gives the glass about 40 % of the two-way model's
difference. So B's glass is scaled from A's two-way 7.9 MPa by the ratio of the two single-model differences
(B against A's run-1 recipe case h2ar60_950_coarse, whose single-model difference anchors the 7.9 MPa).

    python options/b_post.py optB2_top950_pre0
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cht"))
sys.path.insert(0, str(HERE))
import post  # noqa: E402
from case import RUNS  # noqa: E402
from c_post import cell_data  # noqa: E402

OUT = HERE / "out" / "b"
A_REF = ROOT / "out" / "cht" / "byua_950_sub15.json"
A_ANCHOR = ROOT / "out" / "cht" / "h2ar60_950_coarse.json"
A_TWO_WAY_MPA = 7.9
Z_COUPON_TOP = -9.9e-3
PARTS = ("TOP_FLANGE", "TOP_REDUCER", "CONNECTOR_T", "POSTS_T", "PLATE_T", "SHIELD_T", "STEM_T", "BUTTON_T", "CROSS",
         "VP_FLANGE", "VP_KOVAR", "VP_GLASS", "STAGE_FLANGE", "CONNECTOR", "IN_COUPLING", "IN_KFRING", "EX_KFRING",
         "GV_BODY", "GV_ISORING", "QUARTZ_TUBE", "EX_TEE")


def main(name: str):
    OUT.mkdir(parents=True, exist_ok=True)
    post.OUT = OUT
    s = post.summarize(name)
    case = RUNS / name
    spec = json.loads((case / "spec.json").read_text())
    gap = float(spec.get("variant", {}).get("top_heater", {}).get("gap", 8.0)) * 1e-3
    t = s["time"]
    C, V, T = cell_data(case, t, "gas")
    fits = json.loads((case / "gas_fits.json").read_text())
    rho = spec["P"] * fits["W"] / 1000.0 / (8.314462618 * T)
    mdot = fits["mdot_kg_s"]
    hot = T > 973.15
    r = np.hypot(C[:, 0], C[:, 1])
    between = (r <= 12.7e-3) & (C[:, 2] > Z_COUPON_TOP) & (C[:, 2] < Z_COUPON_TOP + gap)
    gas = dict(volume_L=round(float(V.sum()) * 1e3, 3), volume_above_700C_mL=round(float(V[hot].sum()) * 1e6, 2),
               between_heaters_volume_mL=round(float(V[between].sum()) * 1e6, 2),
               between_heaters_above_700C_mL=round(float(V[between & hot].sum()) * 1e6, 2),
               between_heaters_mean_C=round(float(np.average(T[between], weights=V[between]) - 273.15), 1),
               stirred_tank_time_above_700C_s=round(float((rho * V)[hot].sum() / mdot), 3),
               cell_residence_s=round(float((rho * V).sum() / mdot), 1),
               note="time above 700 C as the stirred tank sees it (chem/loop.py's model): the gas mass above 700 C "
                    "over the mass flow; the cell is well mixed (90 s mean residence), so this is the mean time a "
                    "gas parcel spends above 700 C before it leaves, not a plug-flow path")
    a = json.loads(A_REF.read_text())
    anc = json.loads(A_ANCHOR.read_text())
    p = s["parts"]
    dT_b = p["VP_GLASS"]["max_C"] - p["VP_GLASS"]["min_C"]
    dT_a = a["parts"]["VP_GLASS"]["max_C"] - a["parts"]["VP_GLASS"]["min_C"]
    dT_anchor = anc["parts"]["VP_GLASS"]["max_C"] - anc["parts"]["VP_GLASS"]["min_C"]
    glass = dict(hottest_C=p["VP_GLASS"]["max_C"], coldest_C=p["VP_GLASS"]["min_C"], dT_single_model_K=round(dT_b, 1),
                 option_A_sub15_dT_single_model_K=round(dT_a, 1), anchor_h2ar60_dT_single_model_K=round(dT_anchor, 1),
                 peak_tension_MPa_scaled=round(A_TWO_WAY_MPA * dT_b / dT_anchor, 1),
                 option_A_sub15_scaled_MPa=round(A_TWO_WAY_MPA * dT_a / dT_anchor, 1),
                 allowable_MPa="4 to 6 (SCHOTT TIE-33, long term)",
                 method="A's two-way 7.9 MPa scaled by the ratio of single-model glass differences (see docstring)")
    parts = {k: dict(B=p[k]["max_C"], A=a["parts"].get(k, {}).get("max_C")) for k in PARTS if k in p}
    for k in ("TOP_NIPPLE", "TOP_BLANK"):
        if k in a["parts"]:
            parts[k] = dict(B=None, A=a["parts"][k]["max_C"])
    out = dict(name=name, heater_bottom_W=s["heater_W"], heater_top_W=s.get("heater_top_W"),
               coupon_top=s["coupon_top"], uniform_zone_coupon=s["uniform_zone_coupon"],
               squares=_squares(name), convergence=s["convergence"], parts_change=s.get("parts_change", {}).get(
                   "largest_change"), gas_speed=s.get("gas_speed"), gas=gas, viewport_glass=glass,
               parts_max_C=parts, limits_C=dict(FKM=204, PEEK_glass_transition=143, feedthrough_insert=250,
                                                CF_copper_gasket=450, gate_valve_FKM=120),
               option_A=dict(heater_W=a["heater_W"], coupon_top=a["coupon_top"]))
    (OUT / f"{name}_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def _squares(name):
    import csv
    rows = list(csv.DictReader(open(OUT / f"{name}_zone.csv")))
    return {f"{int(float(r['size_mm']))}mm": dict(range_K=float(r["square_range_K"]), dev_K=float(r["square_dev_K"]))
            for r in rows if r["surface"] == "coupon" and float(r["size_mm"]) in (10.0, 12.0, 13.0, 14.0)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    a = ap.parse_args()
    o = main(a.name)
    print(json.dumps({k: o[k] for k in ("heater_bottom_W", "heater_top_W", "coupon_top", "uniform_zone_coupon",
                                        "squares", "gas", "viewport_glass", "convergence")}, indent=1))
