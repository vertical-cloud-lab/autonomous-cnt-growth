#!/usr/bin/env python3
"""Option C: a prior on the furnace wall profile's parameters, and the coupon's radiative offset from the profile.

1. The prior. MTI's product page for the OTF-1200X-S (the furnace option C uses for both zones, bom.csv G1) gives
   "Constant temperature zone: 2.3" (60mm) (+/-2 C) @ 600 C". Such a zone is measured with a thermocouple slid
   along the tube's axis, and a bead on the axis does not read the wall beside it: it reads the radiative mean of the
   bore it sees (fit_traverse.probe_view), which runs 30 to 75 K below the wall in the tapers and makes every profile's
   zone 10 to 30 mm shorter than the wall's own. So for each profile of the family (family.py: flat half-length a,
   taper shape), this runs the 1D tube model (../../c_gas1d.solve, imported) with the growth furnace alone at 600 C
   and a trickle of gas (50 sccm), takes what a bead would read along the axis, finds the length within 2 K of its
   center reading, and weights the profile by how well that length matches 60 mm: exp(-(Z - 60)^2 / (2 * 25^2)),
   25 mm allowing for how the maker measured it (end plugs, no flow, one unit, a different temperature). If the
   "+/-2 C" is read against the set point, the bead at the center also reads within about 2 K of it. The model has no
   end plugs, so even the modeled profile's center reads low (6.5 K for a bead, 3.2 K for the wall); the second factor
   allows the modeled profile's own deficit plus a 3 K spread: exp(-max(0, deficit - deficit_modeled)^2 / (2 * 3^2)).
   It rules out the steepest tapers. All shapes start with equal weight and a with equal weight on the grid. Two other
   weightings are kept as sensitivities: the zone term alone, and the wall-read version (zone and center read off the
   wall itself, as if the probe touched it), which favors steeper profiles.
2. The coupon's offset. PR 89's coupon fit (../../sweep-c/out/coupon_fits.json) was made with the modeled profile only.
   A shorter flat zone also leaves the coupon seeing cooler tube wall. That part is carried here as
   alpha * (the radiative mean wall temperature the coupon sees, T_eff, minus the modeled profile's), with alpha set
   so that PR 89's one 3D check comes out right: both flat zones 50 mm shorter (a = 50 mm, cos^2) moved recipe A's
   coupon (1,200 sccm, 750 C preheat) from 12.3 to 17.4 K below the set point, of which the fit's gas term explains
   beta_g * (change in the gas's deficit at the coupon).

    python options/transient-c/profile/prior.py        # 20 solves of the 1D model, no chemistry; writes out/prior_inputs.json
"""
from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TC = HERE.parent
OPT = TC.parent
for p in (str(OPT / "sweep-c"), str(TC), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common as C  # noqa: E402
import c_gas1d as G1  # noqa: E402
import family as F  # noqa: E402
import sensitivity as S  # noqa: E402

OUT = HERE / "out"
SPEC_ZONE_MM, SPEC_SIGMA_MM, SPEC_T_C, SPEC_BAND_K = 60.0, 25.0, 600.0, 2.0
CENTER_SIGMA_K = 3.0                              # spread allowed beyond the modeled profile's own no-plug deficit
OFFSET_3D_MODELED, OFFSET_3D_A50 = 12.3, 17.4     # PR 89: out/3d/c3_00_* and out/3d/wp_-50mm_* (coupon_top offset)


def zone_mm(x_mm, T_K, band_K):
    """Length of the contiguous stretch around x = 0 within band_K of the value at x = 0."""
    i0 = int(np.argmin(np.abs(x_mm)))
    ok = T_K >= T_K[i0] - band_K
    lo = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    hi = i0
    while hi < len(ok) - 1 and ok[hi + 1]:
        hi += 1
    return float(x_mm[hi] - x_mm[lo] + 5.0)


def probe_profile(r: dict, half_mm: float = 230.0) -> tuple[np.ndarray, np.ndarray]:
    """What a small bead on the axis reads (K) at every grid point within +/-half_mm of the growth furnace's center."""
    m = np.abs(r["x_mm"]) <= half_mm
    xs = r["x_mm"][m]
    Tv = np.array([S.t_eff(r["Tw"], S.view_weights(r["x_mm"] - x0, r["edges_mm"] - x0)) for x0 in xs])
    return xs, Tv


def center_like(deficit: float, allowance: float) -> float:
    return float(np.exp(-0.5 * (max(0.0, deficit - allowance) / CENTER_SIGMA_K) ** 2))


def solve_with(profile, *args, **kw):
    base = G1.furnace_profile
    G1.furnace_profile = profile
    try:
        return G1.solve(*args, **kw)
    finally:
        G1.furnace_profile = base


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    X = C.mixture(1.4, 0.0, "Ar", 0.0)
    r0 = solve_with(F.make(**F.MODELED), None, SPEC_T_C, gas=X, sccm=50.0)
    xs0, Tv0 = probe_profile(r0)
    bias_probe = SPEC_T_C - (float(np.interp(0.0, xs0, Tv0)) - 273.15)
    bias_wall = SPEC_T_C - (float(np.interp(0.0, r0["x_mm"], r0["Tw"])) - 273.15)
    zones = []
    for shape in F.SHAPES:
        for a in F.A_GRID:
            t0 = time.time()
            r = solve_with(F.make(a, shape, 0.0), None, SPEC_T_C, gas=X, sccm=50.0)
            xs, Tv = probe_profile(r)
            z2 = zone_mm(xs, Tv, SPEC_BAND_K)
            z4 = zone_mm(xs, Tv, 2 * SPEC_BAND_K)
            z2w = zone_mm(r["x_mm"], r["Tw"], SPEC_BAND_K)
            deficit = SPEC_T_C - (float(np.interp(0.0, xs, Tv)) - 273.15)
            deficit_w = SPEC_T_C - (float(np.interp(0.0, r["x_mm"], r["Tw"])) - 273.15)
            like_z = float(np.exp(-0.5 * ((z2 - SPEC_ZONE_MM) / SPEC_SIGMA_MM) ** 2))
            like_c = center_like(deficit, bias_probe)
            like_w = float(np.exp(-0.5 * ((z2w - SPEC_ZONE_MM) / SPEC_SIGMA_MM) ** 2)) * center_like(deficit_w, bias_wall)
            zones.append(dict(a_mm=a, shape=shape, zone_2K_mm=z2, zone_4K_mm=z4, center_deficit_K=deficit,
                              zone_2K_mm_wall=z2w, center_deficit_K_wall=deficit_w,
                              likelihood_zone=like_z, likelihood_center=like_c, likelihood=like_z * like_c,
                              likelihood_wall=like_w,
                              probe_C_center=float(np.interp(0.0, xs, Tv) - 273.15),
                              wall_C_center=float(np.interp(0.0, r["x_mm"], r["Tw"]) - 273.15),
                              wall_C_at_100mm=float(np.interp(100.0, r["x_mm"], r["Tw"]) - 273.15),
                              probe_C_at_100mm=float(np.interp(100.0, xs, Tv) - 273.15),
                              seconds=round(time.time() - t0, 1)))
            print(json.dumps(zones[-1]), flush=True)
    tot = sum(z["likelihood"] for z in zones)
    tz = sum(z["likelihood_zone"] for z in zones)
    tw = sum(z["likelihood_wall"] for z in zones)
    for z in zones:
        z["weight"] = z["likelihood"] / tot
        z["weight_zone_only"] = z["likelihood_zone"] / tz
        z["weight_wall"] = z["likelihood_wall"] / tw
    # alpha from PR 89's 3D check (recipe A: H2 500 + C2H4 700 sccm, 1,200 sccm, preheat 750 C, growth 750 C)
    fits = json.loads((OPT / "sweep-c" / "out" / "coupon_fits.json").read_text())["fits"]["offset_K"]
    bg = fits["beta"][fits["features"].index("g")]
    cal = {}
    for lab, prof in (("modeled", F.make(100.0, "cos2", 0.0)), ("a50_cos2", F.make(50.0, "cos2", 0.0))):
        r = solve_with(prof, 750.0, 750.0, sccm=1200.0)
        w = S.view_weights(r["x_mm"], r["edges_mm"])
        cal[lab] = dict(T_eff_C=S.t_eff(r["Tw"], w) - 273.15,
                        gas_C_at_coupon=float(np.interp(0.0, r["edges_mm"], r["Tg_edge"]) - 273.15))
    d_teff = cal["a50_cos2"]["T_eff_C"] - cal["modeled"]["T_eff_C"]
    d_g = -(cal["a50_cos2"]["gas_C_at_coupon"] - cal["modeled"]["gas_C_at_coupon"])
    alpha = ((OFFSET_3D_A50 - OFFSET_3D_MODELED) - bg * d_g) / (-d_teff)
    out = dict(spec=dict(zone_mm=SPEC_ZONE_MM, sigma_mm=SPEC_SIGMA_MM, T_C=SPEC_T_C, band_K=SPEC_BAND_K,
                         reading="a bead on the tube's axis (radiative view of the bore, 22 mm radius)",
                         center_bias_K=bias_probe, center_bias_K_wall=bias_wall, center_sigma_K=CENTER_SIGMA_K,
                         source="MTI Corporation, OTF-1200X-S product page, specifications (fetched 2026-12-16)"),
               zones=zones, calibration=dict(cases=cal, d_T_eff_K=d_teff, d_gas_deficit_K=d_g, beta_g=bg,
                                             d_offset_3D_K=OFFSET_3D_A50 - OFFSET_3D_MODELED, alpha=alpha))
    (OUT / "prior_inputs.json").write_text(json.dumps(out, indent=1) + "\n")
    print("alpha", round(alpha, 3), "dT_eff", round(d_teff, 2), "d_g", round(d_g, 2))
    for z in sorted(zones, key=lambda z: -z["weight"])[:8]:
        print(f"a {z['a_mm']:5.0f} {z['shape']:6s} zone {z['zone_2K_mm']:5.0f} mm  center -{z['center_deficit_K']:4.1f} K"
              f"  weight {z['weight']:.3f} (zone only {z['weight_zone_only']:.3f}, wall-read {z['weight_wall']:.3f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
