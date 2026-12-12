#!/usr/bin/env python3
"""Thin-film physics behind the catalyst-thickness metrology comparison (SIMULATED numbers).

Answers, for the catalyst stack the instrument grows forests on (Fe about 0.5 to 7 nm on Al2O3
about 10 to 70 nm, on Si with its native oxide):

  1. Ellipsometry: how much Psi and Delta change per nm of Al2O3 and per nm of Fe (metallic in
     vacuum, or oxidized to Fe2O3 in air), the thickness precision that implies for a stated
     instrument noise, the correlation when Al2O3 and Fe are fitted together, and the bias when the
     oxide's optical constants are wrong (Fe3O4 assumed, Fe2O3 true).
  2. White-light interferometry: the phase change on reflection between a bare and a Fe-coated area,
     as an apparent height error, against the real step.
  3. Optical monitor in the evaporator: transmission through a glass witness and reflectance of the
     coupon, per nm of metallic Fe.
  4. QCM: frequency shift of a 6 MHz crystal per nm of Fe and Al2O3 (Sauerbrey).
  5. X-ray reflectivity: fringe periods and the beam footprint on a 20 mm coupon.
  6. Gradient coupons: thickness spread inside one measurement spot.

Optical constants: metrology/analysis/nk/*.csv, extracted from the refractiveindex.info database
(CC0 1.0, commit e6d15e364f70): Fe (Johnson and Christy 1974), Si (Green 2008), amorphous Al2O3
(Boidin et al. 2016, pulsed-laser deposited, k = 0), Fe2O3 and Fe3O4 (Querry 1985). SiO2 native
oxide from Malitson's Sellmeier formula. Bulk constants are a stand-in: films under a few nm differ
from bulk, which is why every optical method needs a reference calibration (README section 4).

    python metrology/analysis/thin_film_optics.py      # writes out/thin_film_optics.json and .md

Standard library plus numpy.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# ---------------------------------------------------------------- inputs (each with its source)
FS1_WAVELENGTHS_NM = [465.0, 525.0, 580.0, 635.0]  # Film Sense FS-1 LED wavelengths (maker's page; research/optical.md)
SE_RANGE_NM = np.arange(400.0, 1001.0, 10.0)       # a typical spectroscopic ellipsometer range (e.g. Woollam alpha 2.0)
AOI_DEG = [65.0, 70.0]
SIGMA_DELTA_DEG = 0.02   # assumed per-wavelength noise in Delta (agent-proposed; typical research SE, see README)
SIGMA_PSI_DEG = 0.01     # assumed per-wavelength noise in Psi
NATIVE_SIO2_NM = 1.5     # native oxide on Si (assumed)
FE_TO_FE2O3 = 2.14       # thickness ratio when Fe oxidizes fully to Fe2O3: molar volume per Fe atom, 15.14 / 7.09 cm3/mol
FE_TO_FE3O4 = 2.09       # same for Fe3O4: 14.83 / 7.09 cm3/mol
RHO_FE = 7.874           # g/cm3, iron
RHO_AL2O3 = (3.0, 3.95)  # g/cm3, evaporated amorphous film (about 3.0) to sapphire (3.95)
QCM_F0_HZ = 6.0e6        # 6 MHz AT-cut crystal (Inficon and Sycon standard)
RHO_Q, MU_Q = 2.648, 2.947e11   # quartz density (g/cm3) and shear modulus (g cm^-1 s^-2), Sauerbrey constants
CU_KALPHA_NM = 0.15406


def load_nk(name: str):
    rows = []
    with open(HERE / "nk" / f"{name}.csv") as fh:
        for r in csv.reader(l for l in fh if not l.startswith("#")):
            if r[0] == "wavelength_um":
                continue
            rows.append([float(x) for x in r])
    a = np.array(rows)
    lam_nm = a[:, 0] * 1000.0
    return lambda w: np.interp(w, lam_nm, a[:, 1]) + 1j * np.interp(w, lam_nm, a[:, 2])


def sio2(w_nm):
    l2 = (np.asarray(w_nm) / 1000.0) ** 2
    n2 = 1 + 0.6961663 * l2 / (l2 - 0.0684043 ** 2) + 0.4079426 * l2 / (l2 - 0.1162414 ** 2) \
        + 0.8974794 * l2 / (l2 - 9.896161 ** 2)
    return np.sqrt(n2) + 0j


NK = {"Si": load_nk("Si_Green2008"), "Al2O3": load_nk("Al2O3_Boidin2016"), "Fe": load_nk("Fe_Johnson1974"),
      "Fe2O3": load_nk("Fe2O3_Querry1985o"), "Fe3O4": load_nk("Fe3O4_Querry1985"), "SiO2": sio2,
      "air": lambda w: 1.0 + 0j, "glass": lambda w: 1.46 + 0j}


def _cos(N, s0):
    """cos(theta) in a medium of index N (n + ik) for ambient N0 sin(theta0) = s0; decaying branch."""
    c = np.sqrt(1 - (s0 / N) ** 2 + 0j)
    return np.where(np.imag(N * c) < 0, -c, c)


def reflect(layers, sub, w_nm, aoi_deg, amb="air"):
    """Complex r_s, r_p of ambient / layers (top first: [(material, nm), ...]) / substrate.
    Convention: N = n + ik, exp(-i w t); r_p = (N2 cos1 - N1 cos2) / (N2 cos1 + N1 cos2)."""
    n0 = NK[amb](w_nm)
    s0 = n0 * math.sin(math.radians(aoi_deg))
    media = [n0] + [NK[m](w_nm) for m, _ in layers] + [NK[sub](w_nm)]
    thick = [0.0] + [d for _, d in layers] + [0.0]
    cos = [_cos(N, s0) for N in media]
    out = []
    for pol in "sp":
        R = None
        for j in range(len(media) - 2, -1, -1):  # interface j / j+1, from the substrate up
            N1, N2, c1, c2 = media[j], media[j + 1], cos[j], cos[j + 1]
            r = (N1 * c1 - N2 * c2) / (N1 * c1 + N2 * c2) if pol == "s" else (N2 * c1 - N1 * c2) / (N2 * c1 + N1 * c2)
            if R is None:
                R = r
            else:
                beta = 2 * np.pi * thick[j + 1] * media[j + 1] * cos[j + 1] / w_nm
                e = np.exp(2j * beta)
                R = (r + R * e) / (1 + r * R * e)
        out.append(R)
    return out[0], out[1]


def psi_delta(layers, sub, w_nm, aoi):
    rs, rp = reflect(layers, sub, w_nm, aoi)
    rho = rp / rs
    return np.degrees(np.arctan(np.abs(rho))), np.degrees(np.angle(rho))


def stack(d_al2o3, fe_nm=0.0, fe_state="Fe2O3"):
    """Top-first layer list for Fe (d nm of metal, or its oxide) on Al2O3 on native SiO2."""
    layers = []
    if fe_nm > 0:
        layers.append(("Fe", fe_nm) if fe_state == "Fe" else
                      (fe_state, fe_nm * (FE_TO_FE2O3 if fe_state == "Fe2O3" else FE_TO_FE3O4)))
    return layers + [("Al2O3", d_al2o3), ("SiO2", NATIVE_SIO2_NM)]


def jac(fun, x0, h=1e-3):
    """Numerical derivative of a vector function of thickness (nm)."""
    return (np.asarray(fun(x0 + h)) - np.asarray(fun(x0 - h))) / (2 * h)


def se_sensitivity(waves, aoi, d_al, fe_nm, state):
    """dPsi/dd and dDelta/dd (deg/nm) for Al2O3 and for Fe (per nm of the original metal)."""
    def pdv(d_a, d_f):
        p, d = psi_delta(stack(d_a, d_f, state), "Si", np.asarray(waves), aoi)
        return np.concatenate([p, np.unwrap(np.radians(d)) * 180 / np.pi])
    ga = jac(lambda x: pdv(x, fe_nm), d_al)
    gf = jac(lambda x: pdv(d_al, x), fe_nm) if fe_nm > 0 else None
    n = len(waves)
    w = np.concatenate([np.full(n, 1 / SIGMA_PSI_DEG ** 2), np.full(n, 1 / SIGMA_DELTA_DEG ** 2)])
    res = {"dDelta_dAl2O3_deg_per_nm_max": float(np.max(np.abs(ga[n:]))),
           "sigma_Al2O3_alone_nm": float(1 / math.sqrt(np.sum(w * ga ** 2)))}
    if gf is not None:
        F = np.array([[np.sum(w * ga * ga), np.sum(w * ga * gf)], [np.sum(w * gf * ga), np.sum(w * gf * gf)]])
        C = np.linalg.inv(F)
        res.update({"dDelta_dFe_deg_per_nm_max": float(np.max(np.abs(gf[n:]))),
                    "dPsi_dFe_deg_per_nm_max": float(np.max(np.abs(gf[:n]))),
                    "sigma_Fe_alone_nm": float(1 / math.sqrt(np.sum(w * gf ** 2))),
                    "sigma_Fe_joint_nm": float(math.sqrt(C[1, 1])),
                    "sigma_Al2O3_joint_nm": float(math.sqrt(C[0, 0])),
                    "corr_Al2O3_Fe": float(C[0, 1] / math.sqrt(C[0, 0] * C[1, 1]))})
    return res


def oxide_bias(waves, aoi, d_al, fe_nm):
    """Fit the Fe thickness with Fe3O4 constants to data made with Fe2O3: the bias in nm of Fe."""
    true_p, true_d = psi_delta(stack(d_al, fe_nm, "Fe2O3"), "Si", np.asarray(waves), aoi)
    grid = np.linspace(0.02, 4 * fe_nm, 4000)
    cost = [np.sum(((psi_delta(stack(d_al, g, "Fe3O4"), "Si", np.asarray(waves), aoi)[0] - true_p) / SIGMA_PSI_DEG) ** 2
                   + ((psi_delta(stack(d_al, g, "Fe3O4"), "Si", np.asarray(waves), aoi)[1] - true_d) / SIGMA_DELTA_DEG) ** 2)
            for g in grid]
    return float(grid[int(np.argmin(cost))] - fe_nm)


def wli_phase_error(d_al, fe_nm, w_nm=575.0):
    """Apparent height error (nm) of a white-light interferometer across a bare / Fe2O3-coated step."""
    rb, _ = reflect(stack(d_al), "Si", w_nm, 0.0)
    rc, _ = reflect(stack(d_al, fe_nm, "Fe2O3"), "Si", w_nm, 0.0)
    dphi = np.angle(rc / rb)
    return float(abs(dphi) * w_nm / (4 * np.pi)), float(fe_nm * FE_TO_FE2O3)


def monitor(fe_nm, w_nm=633.0):
    """Transmission of vacuum / Fe film / glass (relative to bare glass) and reflectance change of
    vacuum / Fe / Al2O3 10 nm / SiO2 / Si, at normal incidence."""
    n0, n1, n2 = 1.0, NK["Fe"](w_nm), NK["glass"](w_nm)
    r01, r12 = (n0 - n1) / (n0 + n1), (n1 - n2) / (n1 + n2)
    t01, t12 = 2 * n0 / (n0 + n1), 2 * n1 / (n1 + n2)
    b = 2 * np.pi * n1 * fe_nm / w_nm
    t = t01 * t12 * np.exp(1j * b) / (1 + r01 * r12 * np.exp(2j * b))
    T = (n2.real / n0) * abs(t) ** 2
    T0 = (n2.real / n0) * abs(2 * n0 / (n0 + n2)) ** 2
    R = abs(reflect([("Fe", fe_nm)] + stack(10.0), "Si", w_nm, 0.0, amb="air")[0]) ** 2
    R0 = abs(reflect(stack(10.0), "Si", w_nm, 0.0, amb="air")[0]) ** 2
    return float(T / T0 - 1), float(R / R0 - 1)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    res = {"inputs": {"fs1_wavelengths_nm": FS1_WAVELENGTHS_NM, "se_range_nm": [400, 1000, 10],
                      "sigma_delta_deg": SIGMA_DELTA_DEG, "sigma_psi_deg": SIGMA_PSI_DEG,
                      "native_sio2_nm": NATIVE_SIO2_NM, "fe_to_fe2o3": FE_TO_FE2O3, "fe_to_fe3o4": FE_TO_FE3O4},
           "ellipsometry": [], "wli": [], "monitor": [], "qcm": {}, "xrr": {}, "gradient": {}}
    cases = [(10.0, 0.5), (10.0, 1.0), (10.0, 2.0), (50.0, 4.0)]
    for label, waves in (("FS-1, 4 wavelengths", FS1_WAVELENGTHS_NM), ("spectroscopic 400-1000 nm", SE_RANGE_NM)):
        for aoi in AOI_DEG:
            for d_al, fe in cases:
                for state in ("Fe2O3", "Fe"):
                    r = se_sensitivity(waves, aoi, d_al, fe, state)
                    r.update({"instrument": label, "aoi_deg": aoi, "Al2O3_nm": d_al, "Fe_nm": fe,
                              "Fe_state": "oxidized in air (Fe2O3)" if state == "Fe2O3" else "metal in vacuum"})
                    if state == "Fe2O3":
                        r["bias_if_Fe3O4_assumed_nm"] = oxide_bias(waves, aoi, d_al, fe)
                    res["ellipsometry"].append(r)
    for d_al, fe in cases:
        err, step = wli_phase_error(d_al, fe)
        res["wli"].append({"Al2O3_nm": d_al, "Fe_nm": fe, "true_step_nm": step, "phase_error_nm": err})
    for fe in (0.5, 1.0, 2.0, 4.0):
        dT, dR = monitor(fe)
        res["monitor"].append({"Fe_nm": fe, "transmission_change": dT, "reflectance_change_on_coupon": dR})
    cf = 2 * QCM_F0_HZ ** 2 / math.sqrt(RHO_Q * MU_Q) * 1e-6  # Hz per (ug/cm2)
    res["qcm"] = {"sensitivity_Hz_per_ug_cm2": cf, "Fe_Hz_per_nm": cf * RHO_FE * 0.1,
                  "Al2O3_Hz_per_nm": [cf * r * 0.1 for r in RHO_AL2O3], "Fe_ug_cm2_per_nm": RHO_FE * 0.1}
    res["xrr"] = {"fringe_period_2theta_deg": {f"{d} nm": math.degrees(CU_KALPHA_NM / d) for d in (1.0, 2.0, 10.0, 50.0)},
                  "footprint_mm": {f"beam {h} mm at {th} deg": h / math.sin(math.radians(th))
                                   for h in (0.05, 0.1) for th in (0.2, 0.5, 1.0)}}
    slope = (2.0 - 0.5) / 20.0  # nm of Fe per mm: a 0.5 to 2 nm wedge across a 20 mm coupon
    res["gradient"] = {"wedge_nm_per_mm": slope, "notes": "spot 1 mm wide; length 1 mm / cos(AOI)",
                       "spread_short_axis_along_gradient_nm": slope * 1.0,
                       "spread_long_axis_along_gradient_nm_at_65": slope * 1.0 / math.cos(math.radians(65)),
                       "spread_long_axis_along_gradient_nm_at_70": slope * 1.0 / math.cos(math.radians(70))}
    (OUT / "thin_film_optics.json").write_text(json.dumps(res, indent=1))

    L = ["# Thin-film physics behind the metrology comparison (SIMULATED)", "",
         "Written by `thin_film_optics.py`; bulk optical constants, so treat every number as a scale, not a spec. "
         f"Assumed noise per wavelength: Delta {SIGMA_DELTA_DEG} deg, Psi {SIGMA_PSI_DEG} deg.", "",
         "## Ellipsometry", "",
         "| Instrument | AOI | Al2O3, Fe (nm) | Fe state | dDelta/dFe (deg/nm) | sigma Fe alone (nm) | sigma Fe, Al2O3 fitted too (nm) | correlation | bias if Fe3O4 assumed (nm) | sigma Al2O3 alone (nm) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["ellipsometry"]:
        L.append(f"| {r['instrument']} | {r['aoi_deg']:.0f} | {r['Al2O3_nm']:.0f}, {r['Fe_nm']:.1f} | {r['Fe_state']} | "
                 f"{r['dDelta_dFe_deg_per_nm_max']:.2f} | {r['sigma_Fe_alone_nm']:.4f} | {r['sigma_Fe_joint_nm']:.3f} | "
                 f"{r['corr_Al2O3_Fe']:+.3f} | {('%+.3f' % r['bias_if_Fe3O4_assumed_nm']) if 'bias_if_Fe3O4_assumed_nm' in r else 'n/a'} | {r['sigma_Al2O3_alone_nm']:.4f} |")
    L += ["", "## White-light interferometry across a bare / oxidized-Fe step (575 nm, normal incidence)", "",
          "| Al2O3 (nm) | Fe (nm) | true step, Fe2O3 (nm) | phase-change error (nm) |", "|---|---|---|---|"]
    L += [f"| {r['Al2O3_nm']:.0f} | {r['Fe_nm']:.1f} | {r['true_step_nm']:.2f} | {r['phase_error_nm']:.2f} |" for r in res["wli"]]
    L += ["", "## Optical monitor in vacuum (633 nm, normal incidence)", "",
          "| Fe (nm) | transmission change, glass witness | reflectance change, coupon |", "|---|---|---|"]
    L += [f"| {r['Fe_nm']:.1f} | {100 * r['transmission_change']:+.1f} % | {100 * r['reflectance_change_on_coupon']:+.1f} % |" for r in res["monitor"]]
    q = res["qcm"]
    L += ["", "## QCM (6 MHz, Sauerbrey)", "",
          f"{q['sensitivity_Hz_per_ug_cm2']:.1f} Hz per ug/cm2: 1 nm of Fe ({q['Fe_ug_cm2_per_nm']:.3f} ug/cm2) shifts the crystal "
          f"{q['Fe_Hz_per_nm']:.1f} Hz; 1 nm of Al2O3, {q['Al2O3_Hz_per_nm'][0]:.1f} to {q['Al2O3_Hz_per_nm'][1]:.1f} Hz.", "",
          "## X-ray reflectivity (Cu K-alpha)", "",
          "Fringe period in 2-theta: " + "; ".join(f"{k}: {v:.2f} deg" for k, v in res["xrr"]["fringe_period_2theta_deg"].items()) + ".", "",
          "Footprint along the beam: " + "; ".join(f"{k}: {v:.1f} mm" for k, v in res["xrr"]["footprint_mm"].items()) + ".", "",
          "## A gradient coupon (0.5 to 2 nm of Fe across 20 mm)", "",
          f"{slope:.3f} nm per mm. Inside a 1 mm wide ellipsometer spot: {res['gradient']['spread_short_axis_along_gradient_nm']:.3f} nm "
          f"with the gradient across the plane of incidence, {res['gradient']['spread_long_axis_along_gradient_nm_at_70']:.3f} nm with it along "
          "the plane of incidence at 70 deg."]
    (OUT / "thin_film_optics.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
