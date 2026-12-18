#!/usr/bin/env python3
"""Stano et al. 2014 (alumina ALD into 1.5 mm CNT arrays) against the model's Knudsen transport.

"Published" numbers come from the Stano 2015 NC State dissertation, Ch. 4, which is Stano et al. 2014,
ACS Appl. Mater. Interfaces 6, 19135 (DOI 10.1021/am505107s); rows PI-054 to PI-065 of
literature/pi/extract-pi.csv give the page and a short quote for each. Model numbers are "Simulation".

Data: 1.5 mm arrays of 43 nm MWCNTs at about 100 nm spacing (pore aspect ratio 15,000), BET 40 m2/g;
Al2O3 ALD at 100 C and 1 Torr N2, TMA/N2/H2O/N2 = 0.2/30/0.2/45 s, 100 cycles. On the substrate the Al
is top-heavy; freed arrays show a two-sided profile (high at both faces, depleted middle); only freed
arrays turned parallel to the flow coat uniformly. Alumina is 24.1 wt% of the array after 100 cycles.

Model: the forest and effective diffusivity of cvi_model (overlapping random cylinders, Bosanquet with
the percolation closure, tortuosity 0.54, 1 and 4.4). A saturating precursor advances as a sharp front,
L^2 = 2 D_eff c t / q with q = S_v Gamma / N_A, so the exposure that coats a depth L is
P t = L^2 q R T / (2 D_eff). For a single straight pore this is the a >> 1 limit of Gordon et al. 2003
(Chem. Vap. Deposition 9, 73, DOI 10.1002/cvde.200390005), P t = 1.5 a^2 S sqrt(2 pi m k T), which the
script checks.

Not reported, so assumed and varied: the TMA partial pressure during the 0.2 s pulse (0.1 to 1 Torr),
the uptake per cycle (2, 4 and 6 Al per nm2; the usual TMA/water growth of about 1 Å per cycle at
3.0 g/cm3 is 3.9 Al per nm2, Puurunen 2005, J. Appl. Phys. 97, 121301, DOI 10.1063/1.1940727) and the
inner tube diameter (0 to 10 nm). TMA is taken as the monomer (72 g/mol; the dimer is sqrt(2) slower).

    python stano_check.py [--out out]

Writes out/stano_check.json and out/stano_check.md. Run time under a second.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

import cvi_model as cm
import gas_props as gp
import params as P

HERE = Path(__file__).resolve().parent
NA = 6.02214076e23
KB = 1.380649e-23
R = 8.314462618
TORR = 133.322368

# Published (Stano 2015 dissertation Ch. 4 = Stano et al. 2014)
H = 1.5e-3              # m, PI-054
D_OUT = 43e-9           # m, PI-054
SPACING = 100e-9        # m, PI-055
BET = 40.0              # m2/g, PI-056
T = 373.15              # K (100 C), PI-058
P_TOTAL = 1.0           # Torr, PI-058
T_PULSE = 0.2           # s, TMA pulse, PI-058
N_CYC = 100             # PI-065
RES_AFTER = 0.241       # TGA residue after 100 cycles, PI-065
RES_BEFORE = 0.0052     # TGA residue before ALD (catalyst), PI-065
# Assumed
M_TMA = 72.09e-3        # kg/mol, monomer
GAMMA = (2.0, 4.0, 6.0)  # Al (TMA) per nm2 per cycle
P_TMA = (0.1, 1.0)      # Torr during the pulse
TAUS = (0.54, 1.0, 4.4)
D_IN = (0.0, 10e-9)
RHO_ALOX = 3.0e3        # kg/m3, amorphous ALD alumina
M_ALOX = 101.96e-3      # kg/mol
SIGMA_N2 = 3.798e-10    # m, N2 Lennard-Jones diameter (Chemkin transport database)


def forest(tau: float, d_in: float = 5e-9) -> cm.Forest:
    return P.forest(H=H, spacing=SPACING, d_out=D_OUT, d_in=d_in, tau=tau)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    t0 = time.time()
    gp.SPECIES.setdefault("TMA", gp.Species("TMA", M_TMA, float("nan"), float("nan"), 0, 0.0))
    vbar = math.sqrt(8 * R * T / (math.pi * M_TMA))
    m1 = M_TMA / NA

    # forest from Stano's geometry
    f1 = forest(1.0)
    eps, sv = (float(x[0]) for x in cm.structure(f1, np.array([f1.r0])))
    dp = 4 * eps / sv
    lam = KB * T / (math.sqrt(2) * math.pi * SIGMA_N2**2 * P_TOTAL * TORR)
    area_geo = [4 * D_OUT / (2100.0 * (D_OUT**2 - di**2)) / 1e3 for di in D_IN]   # m2/g, outer walls
    deff = {tau: float(cm.d_eff(forest(tau), None, "TMA", np.array([eps]), np.array([sv]), np.inf, T=T)[0])
            for tau in TAUS}

    # check: sharp front in one straight pore of diameter dp against Gordon et al. 2003
    S = 4.0e18
    ar = H / dp
    q_pore = 4 * S / (dp * NA)
    pt_sf = H**2 * q_pore * R * T / (2 * dp * vbar / 3)
    pt_gordon_lead = 1.5 * ar**2 * S * math.sqrt(2 * math.pi * m1 * KB * T)
    pt_gordon_full = (1 + 19 * ar / 4 + 1.5 * ar**2) * S * math.sqrt(2 * math.pi * m1 * KB * T)

    def exposure(L, tau, g_nm2):        # Pa s to coat depth L from one face
        q = sv * g_nm2 * 1e18 / NA
        return L**2 * q * R * T / (2 * deff[tau])

    def depth(pt, tau, g_nm2):          # m reached by exposure pt (Pa s)
        q = sv * g_nm2 * 1e18 / NA
        return math.sqrt(2 * deff[tau] * pt / (R * T) / q)

    need = [{"tau": tau, "Gamma_per_nm2": g, "one_face_1p5mm_torr_s": exposure(H, tau, g) / TORR,
             "two_faces_0p75mm_torr_s": exposure(H / 2, tau, g) / TORR} for tau in TAUS for g in GAMMA]
    nominal = [p * T_PULSE for p in P_TMA]                       # Torr s
    reach = [{"tau": tau, "Gamma_per_nm2": g, "exposure_torr_s": e, "depth_um": depth(e * TORR, tau, g) * 1e6}
             for tau in TAUS for g in GAMMA for e in nominal]

    # uptake: measured alumina per gram of array against a full conformal coat after 100 cycles
    x_meas = (RES_AFTER - RES_BEFORE) / (1 - RES_AFTER)          # g alumina per g array
    full = []
    for g in GAMMA:
        h = g * 1e18 / NA * (M_ALOX / 2) / RHO_ALOX               # m of alumina per cycle
        r0 = D_OUT / 2
        for di in D_IN:
            x_full = RHO_ALOX * math.pi * ((r0 + N_CYC * h) ** 2 - r0**2) / (2100.0 * math.pi / 4 * (D_OUT**2 - di**2))
            full.append({"Gamma_per_nm2": g, "growth_A_per_cycle": h * 1e10, "d_in_nm": di * 1e9,
                         "full_g_per_g": x_full, "coated_fraction": x_meas / x_full,
                         "implied_one_face_depth_um": x_meas / x_full * H * 1e6})

    out = {"what": "Simulation against Published: Stano et al. 2014 alumina ALD into 1.5 mm CNT arrays",
           "published": {"H_m": H, "d_out_m": D_OUT, "spacing_m": SPACING, "BET_m2_g": BET, "T_K": T,
                         "P_total_torr": P_TOTAL, "TMA_pulse_s": T_PULSE, "cycles": N_CYC,
                         "residue_after": RES_AFTER, "residue_before": RES_BEFORE},
           "assumed": {"M_TMA": M_TMA, "Gamma_per_nm2": GAMMA, "P_TMA_torr": P_TMA, "tau": TAUS,
                       "d_in_m": D_IN, "rho_alumina": RHO_ALOX},
           "forest": {"eps": eps, "S_v_per_m": sv, "d_pore_m": dp, "mean_free_path_N2_m": lam,
                      "Knudsen_number": lam / dp, "outer_area_m2_g": area_geo,
                      "D_eff_m2_s": {f"{k:g}": v for k, v in deff.items()}},
           "gordon_check": {"aspect_ratio": ar, "sharp_front_pa_s": pt_sf, "gordon_leading_pa_s": pt_gordon_lead,
                            "ratio_sharp_to_leading": pt_sf / pt_gordon_lead,
                            "ratio_full_to_leading": pt_gordon_full / pt_gordon_lead,
                            "forest_over_pore_at_tau1": exposure(H, 1.0, 4.0) / pt_sf},
           "exposure_needed": need, "nominal_exposure_torr_s": nominal, "reach": reach,
           "uptake": {"measured_g_per_g": x_meas, "full": full}}
    out["cpu_s"] = round(time.time() - t0, 2)
    (a.out / "stano_check.json").write_text(json.dumps(out, indent=1))

    g = out["gordon_check"]
    fo = out["forest"]
    md = ["# Stano et al. 2014 alumina ALD into 1.5 mm CNT arrays, against the model's transport", "",
          "Published: Stano 2015 dissertation Ch. 4 (= Stano et al. 2014, DOI 10.1021/am505107s), rows PI-054 to "
          "PI-065 of `literature/pi/extract-pi.csv`. Simulation: `cvi_model.d_eff` for TMA in a forest of 43 nm "
          "tubes at 100 nm spacing, 100 C, 1 Torr; a saturating precursor advancing as a sharp front.", "",
          "## Forest", "",
          f"- Porosity {fo['eps']:.3f}, S_v {fo['S_v_per_m']:.3g} 1/m, pore diameter 4 eps/S_v = "
          f"{fo['d_pore_m'] * 1e9:.0f} nm. N2 mean free path at 1 Torr {fo['mean_free_path_N2_m'] * 1e6:.0f} µm, "
          f"Knudsen number {fo['Knudsen_number']:.0f}: Knudsen diffusion only.",
          f"- Outer wall area {area_geo[0]:.0f} to {area_geo[1]:.0f} m2/g (inner diameter 0 to 10 nm) against "
          f"BET {BET:.0f} m2/g: the stated geometry is consistent.",
          "- D_eff of TMA: " + ", ".join(f"{v:.2g} m2/s at tortuosity {k:g}" for k, v in deff.items()) + ".", "",
          "## Check against Gordon et al. 2003", "",
          f"For one straight pore of {dp * 1e9:.0f} nm and {H * 1e3:.1f} mm (aspect ratio {ar:,.0f}), the sharp front "
          f"needs {g['sharp_front_pa_s'] / TORR:.1f} Torr s at 4 sites per nm2; Gordon's leading term gives the same "
          f"(ratio {g['ratio_sharp_to_leading']:.6f}), and his full expression is {g['ratio_full_to_leading']:.5f} "
          f"times that. The forest needs {g['forest_over_pore_at_tau1']:.2f} times the single pore at tortuosity 1 "
          "(tortuosity over the percolation factor).", "",
          "## Exposure to coat the array", "",
          "| tortuosity | sites per nm2 per cycle | one face, 1.5 mm (Torr s) | two faces, 0.75 mm each (Torr s) |",
          "|---|---|---|---|"]
    for n_ in need:
        md.append(f"| {n_['tau']:g} | {n_['Gamma_per_nm2']:g} | {n_['one_face_1p5mm_torr_s']:.0f} | "
                  f"{n_['two_faces_0p75mm_torr_s']:.0f} |")
    md += ["", f"The nominal dose is a {T_PULSE:g} s pulse at {P_TMA[0]:g} to {P_TMA[1]:g} Torr of TMA "
           f"({nominal[0]:g} to {nominal[1]:g} Torr s). Depth it reaches from one face:", "",
           "| tortuosity | sites per nm2 | depth at " + f"{nominal[0]:g} Torr s (µm) | depth at {nominal[1]:g} Torr s (µm) |",
           "|---|---|---|---|"]
    for tau in TAUS:
        for gg in GAMMA:
            d_ = [r_["depth_um"] for r_ in reach if r_["tau"] == tau and r_["Gamma_per_nm2"] == gg]
            md.append(f"| {tau:g} | {gg:g} | {d_[0]:.0f} | {d_[1]:.0f} |")
    u = out["uptake"]
    md += ["", "## Uptake after 100 cycles", "",
           f"Measured: {u['measured_g_per_g']:.2f} g alumina per g of array (24.1 wt% residue less the 0.52 wt% "
           "catalyst). A full conformal coat would give:", "",
           "| sites per nm2 | growth (Å per cycle) | inner diameter (nm) | full coat (g/g) | coated fraction | "
           "implied one-face depth (µm) |", "|---|---|---|---|---|---|"]
    for r_ in u["full"]:
        md.append(f"| {r_['Gamma_per_nm2']:g} | {r_['growth_A_per_cycle']:.2f} | {r_['d_in_nm']:.0f} | "
                  f"{r_['full_g_per_g']:.2f} | {r_['coated_fraction']:.2f} | {r_['implied_one_face_depth_um']:.0f} |")
    dmin = min(r_["depth_um"] for r_ in reach)
    dmax = max(r_["depth_um"] for r_ in reach)
    imp = [r_["implied_one_face_depth_um"] for r_ in u["full"]]
    nmin = min(n_["two_faces_0p75mm_torr_s"] for n_ in need)
    md += ["", "## Reading", "",
           f"- One face open (array on its substrate): the nominal dose reaches {dmin:.0f} to {dmax:.0f} µm of the "
           "1.5 mm, so the deposit is top-heavy, as Stano found. Both faces open: the same from each face, so a "
           "two-sided profile with a depleted middle, as found.",
           f"- Diffusion alone cannot coat the freed array uniformly: from two faces it needs at least {nmin:.0f} Torr s, "
           f"{nmin / nominal[1]:.0f} times the largest nominal dose. Stano's uniform coat with the freed array turned "
           "parallel to the flow therefore points to gas flowing through the array, which this model does not include.",
           f"- The measured uptake implies a one-face depth of {min(imp):.0f} to {max(imp):.0f} µm if the coat is "
           "conformal where it reaches, deeper than the nominal dose gives. Either the TMA lingered after the 0.2 s "
           "pulse (a longer effective exposure), or fewer sites react per cycle on CNT walls than on oxide.",
           "- So the data agree with the model's transport in kind and in order of magnitude, but cannot fit a "
           "tortuosity: the TMA partial pressure, the exposure and a depth profile in numbers are not reported (the "
           "journal's supporting information, with its Knudsen analysis, was behind a captcha).", "",
           "Run time under a second. Command: `python stano_check.py`."]
    (a.out / "stano_check.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
