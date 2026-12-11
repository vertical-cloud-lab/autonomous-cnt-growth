#!/usr/bin/env python3
"""How fast does gas move through a BYU forest? Three checks of the CVI model's forest diffusivity
(labeled "Simulation"; inputs from Run 10's validation data, each file's header gives the source).

1. Kane 2018 (BYU MS thesis, ALD of Al2O3 from TMA into a 1.3 mm BYU forest): the fitted Knudsen
   diffusion constant of TMA at 332 C, 0.3 cm2/s (+/-75 %, source), against what the model assigns
   to the same forest (sigma = 120 um^-2, d = 11 nm) with the isotropic-chord Knudsen diffusivity
   (tau_k = 1) and with Ofori and Sotirchos's parallel-fiber factor (tau_k = 0.541, which is Szmyt
   2017 Eq. 26). The ratio is the tortuosity factor the measurement implies.
2. Song 2011 (Si LPCVD depth profile in a 400 um BYU forest, validate_published.py case V3): the
   tortuosity factor along the tubes that best fits the measured profile at each tube spacing in
   the stated 100-150 nm range (k_s is fixed by the top diameter at every trial, as in V3).
3. BYU's 200 um carbon-infiltrated beams (calibrate_byu.py): can a slower forest diffusivity alone,
   with C2H4 as the only depositing species, give the low density plateau at 950 C (about
   730 kg/m3, Sypherd 2019)? The beam is run with the forest diffusivity divided by tau up to 3000.

    python diffusivity_check.py [--out out]

Writes out/diffusivity_check.json and .md. Run time about 3 min on the 4-vCPU runner.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar

import calibrate_byu as cb
import cvi_model as cm
import gas_props as gp
import validate_published as vp

HERE = Path(__file__).resolve().parent

# Kane 2018 (Run 10: ../validation-data/infiltration/kane2018_knudsen_diffusion_in_forest.csv)
KANE = {"T_C": 332.0, "sigma_um2": 120.0, "d_nm": 11.0, "D_fit_cm2_s": 0.3, "D_rel_unc": 0.75, "M_TMA": 72.09e-3,
        "source": "Kane 2018 BYU MS thesis (scholarsarchive.byu.edu/etd/7124), Sec. 4, p. 22; sigma and d from p. 21"}
TAU_K_PARALLEL = 0.541   # Ofori and Sotirchos 1996 (J. Electrochem. Soc. 143:1962) Table I, parallel fibers, axial Knudsen
# Kane's fit inputs (Run 10's rows in the same file, Kane 2018 Sec. 2.5 p. 13 and Sec. 4.2 p. 21): the active-site density
# on the tubes used in the diffusion fit, and the ALD nucleation density counted on STEM images of more than 100 tubes.
# In Kane's model L^2/D = gamma t with gamma set by dose molecules per adsorption site (pp. 17-18), so for the same
# measured step depths the fitted D scales with the assumed site density (Run 10's note; agent-derived scaling).
KANE_SITES = {"used_um2": 600.0, "counted_um2": 1e4}


def model_knudsen_D(sigma_m2: float, d: float, T: float, M: float, tau_k: float = 1.0) -> dict:
    """Model's effective Knudsen diffusivity along the tubes of an as-grown forest of tubes of outer
    diameter d at areal density sigma: D = eps / tau_k * (d_p / 3) * v, d_p = 4 eps / S_v, S_v = sigma pi d."""
    eps = 1.0 - sigma_m2 * math.pi * d**2 / 4.0
    sv = sigma_m2 * math.pi * d
    dp = 4.0 * eps / sv
    v = math.sqrt(8.0 * gp.R * T / (math.pi * M))
    return {"eps": eps, "S_v_per_m": sv, "d_p_m": dp, "v_m_s": v, "D_m2_s": eps / tau_k * dp / 3.0 * v}


def check_kane() -> dict:
    T = KANE["T_C"] + 273.15
    sig = KANE["sigma_um2"] * 1e12
    d = KANE["d_nm"] * 1e-9
    iso = model_knudsen_D(sig, d, T, KANE["M_TMA"], 1.0)
    par = model_knudsen_D(sig, d, T, KANE["M_TMA"], TAU_K_PARALLEL)
    meas = KANE["D_fit_cm2_s"] * 1e-4
    lo, hi = meas * (1 - KANE["D_rel_unc"]), meas * (1 + KANE["D_rel_unc"])
    # the same measured value read against the forest geometry the CVI runs use (150 nm hex spacing, 8 nm)
    sig_run = 2.0 / (math.sqrt(3.0) * cb.SPACING**2)
    run = model_knudsen_D(sig_run, cb.D_OUT, T, KANE["M_TMA"], 1.0)
    return {"inputs": KANE, "model_isotropic_chord": iso, "model_parallel_fiber": par,
            "measured_D_m2_s": meas, "measured_range_m2_s": [lo, hi],
            "implied_tau_k_kane_geometry": iso["D_m2_s"] / meas,
            "implied_tau_k_kane_geometry_range": [iso["D_m2_s"] / hi, iso["D_m2_s"] / lo],
            "model_D_run_geometry_m2_s": run["D_m2_s"],
            "implied_tau_k_run_geometry": run["D_m2_s"] / meas,
            "site_density": {**KANE_SITES, "ratio": KANE_SITES["counted_um2"] / KANE_SITES["used_um2"],
                             "D_with_counted_sites_m2_s": meas * KANE_SITES["counted_um2"] / KANE_SITES["used_um2"],
                             "implied_tau_k_kane_geometry": iso["D_m2_s"] / (meas * KANE_SITES["counted_um2"] / KANE_SITES["used_um2"]),
                             "implied_tau_k_kane_geometry_range": [iso["D_m2_s"] / (hi * KANE_SITES["counted_um2"] / KANE_SITES["used_um2"]),
                                                                   iso["D_m2_s"] / (lo * KANE_SITES["counted_um2"] / KANE_SITES["used_um2"])]},
            "note": "Kane's fitted D scales with the assumed sigma and d (its +/-75 %); the run geometry row asks what the same "
                    "measured D would mean if Kane's forest had the spacing and diameter the CVI runs use"}


def song_run_tau(spacing: float, d0: float, order: float, k: float, tau_k: float, N: int = 80):
    m_line = 2100.0 * math.pi / 4 * (d0**2 - (d0 / 2) ** 2)
    n = 2.0 / (math.sqrt(3.0) * spacing**2)
    f = cm.Forest(H=vp.SONG["H"], d_out=d0, d_in=d0 / 2, rho_f=n * m_line, rho_wall=2100.0, arrangement="hex",
                  tau=1.0, tau_k=tau_k)
    p = cm.Process(T=vp.SONG["T_K"], P=vp.SONG["P_Pa"], x={"SIH4": 1.0},
                   kinetics={"SIH4": cm.Kinetics(k, 0.0, vp.SONG["T_K"], order=order)}, delta_bl=5e-3,
                   rho_pyc=vp.SI["rho_si"], M_dep=vp.SI["M_si"])
    nm = cm.Numerics(N=N, grade=10.0, t_end=vp.SONG["t_end_s"], n_out=41, rtol=1e-7)
    res = cm.simulate(f, p, nm)
    zc = np.concatenate([[0.0], np.cumsum(res.w)])
    zc = 0.5 * (zc[1:] + zc[:-1])
    return f, res, zc


def song_rms(spacing, d0, order, tau_k, depth, dia):
    def top_err(lk):
        _, res, _ = song_run_tau(spacing, d0, order, math.exp(lk), tau_k)
        return 2 * res.r[-1][-1] * 1e9 - vp.SONG["d_top_nm"]
    lk = brentq(top_err, math.log(1e-6), math.log(1e-1), xtol=1e-4)
    _, res, zc = song_run_tau(spacing, d0, order, math.exp(lk), tau_k)
    d_model = 2 * np.interp(vp.SONG["H"] - depth, zc, res.r[-1])
    return float(np.sqrt(np.mean((d_model - dia) ** 2)) * 1e9), float(d_model[-1] * 1e9), math.exp(lk), float(res.phi[0])


def check_song() -> dict:
    depth, dia = vp.song_data()
    rows = []
    for spacing in (100e-9, 125e-9, 150e-9):
        for d0 in (8e-9, 10e-9):
            for order in (1.0, 0.5):
                rms_par, dbot_par, _, phi_par = song_rms(spacing, d0, order, TAU_K_PARALLEL, depth, dia)
                rms_iso, dbot_iso, _, phi_iso = song_rms(spacing, d0, order, 1.0, depth, dia)
                opt = minimize_scalar(lambda lt: song_rms(spacing, d0, order, math.exp(lt), depth, dia)[0],
                                      bounds=(math.log(0.05), math.log(20.0)), method="bounded", options={"xatol": 0.02})
                tau_best = math.exp(opt.x)
                rms_best, dbot_best, _, _ = song_rms(spacing, d0, order, tau_best, depth, dia)
                rows.append({"spacing_nm": spacing * 1e9, "d0_nm": d0 * 1e9, "order": order,
                             "rms_nm_tau1": rms_iso, "d_bottom_nm_tau1": dbot_iso, "phi0_tau1": phi_iso,
                             "rms_nm_tau0541": rms_par, "d_bottom_nm_tau0541": dbot_par,
                             "tau_k_best": tau_best, "rms_nm_best": rms_best, "d_bottom_nm_best": dbot_best,
                             "best_at_bound": bool(opt.x <= math.log(0.05) + 0.05 or opt.x >= math.log(20.0) - 0.05)})
    return {"d_bottom_measured_nm": float(dia[-1] * 1e9), "rows": rows}


def check_beam_single_species(taus=(1.0, 4.5, 30.0, 300.0, 3000.0)) -> dict:
    """950 C beams with C2H4 only (stage-1 bulk kinetics, no capping precursor), forest diffusivity / tau."""
    cal = json.loads((HERE / "out" / "calibrate_byu.json").read_text())
    st1 = cal["fit"]["stages"]["stage1_bulk"]
    meas = [r for r in cal["fit_table"] if r["T_C"] == 950.0]
    times = [r["t_min"] for r in meas]
    rows = []
    for tau in taus:
        rho = cb.beam_density(950.0, times, st1["k900"], st1["Ea_kJ"] * 1e3, cb.EPS_P, Nx=24, Nz=36, tau=tau)
        rows.append({"tau": tau, "rho_model": [float(x) for x in rho]})
    return {"k900_m_s": st1["k900"], "Ea_kJ_mol": st1["Ea_kJ"], "times_min": times,
            "rho_measured": [r["rho_measured"] for r in meas], "rows": rows}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    t0 = time.time()
    kane = check_kane()
    beam = check_beam_single_species()
    song = check_song()
    out = {"kane2018": kane, "song2011": song, "beam_single_species_950C": beam, "cpu_s": round(time.time() - t0, 1)}
    (a.out / "diffusivity_check.json").write_text(json.dumps(out, indent=1))

    k = kane
    md = ["# Forest diffusivity: three checks (simulation)", "",
          "## 1. Kane 2018: TMA in a 1.3 mm BYU forest (ALD penetration)", "",
          f"Kane's forest (sigma {KANE['sigma_um2']:.0f} um^-2, d {KANE['d_nm']:.0f} nm, TMA at {KANE['T_C']:.0f} C, Knudsen regime):", "",
          "| | D (cm2/s) |", "|---|---|",
          f"| measured (fit to penetration depths), Kane 2018 p. 22 | {k['measured_D_m2_s'] * 1e4:.2f} "
          f"({k['measured_range_m2_s'][0] * 1e4:.2f} to {k['measured_range_m2_s'][1] * 1e4:.2f}) |",
          f"| model, isotropic chord (tau_k = 1) | {k['model_isotropic_chord']['D_m2_s'] * 1e4:.2f} |",
          f"| model, parallel fibers (tau_k = 0.541; Szmyt 2017 Eq. 26) | {k['model_parallel_fiber']['D_m2_s'] * 1e4:.2f} |", "",
          f"Implied tortuosity factor along the tubes: **{k['implied_tau_k_kane_geometry']:.1f}** "
          f"({k['implied_tau_k_kane_geometry_range'][0]:.1f} to {k['implied_tau_k_kane_geometry_range'][1]:.1f}) on Kane's geometry; "
          f"{k['implied_tau_k_run_geometry']:.0f} if the forest had this run's 150 nm spacing and 8 nm tubes.", "",
          f"Kane's fit assumed {k['site_density']['used_um2']:.0f} active sites per um^2 of tube surface, {k['site_density']['ratio']:.0f} "
          f"times fewer than the {k['site_density']['counted_um2']:,.0f} um^-2 nucleation density Kane counted on STEM images "
          "(Sec. 2.5 against Sec. 4.2; the thesis does not explain the difference). The fitted D scales with the assumed site "
          f"density, so with the counted density the same depths give {k['site_density']['D_with_counted_sites_m2_s'] * 1e4:.1f} cm2/s "
          f"and a tortuosity of **{k['site_density']['implied_tau_k_kane_geometry']:.2f}** "
          f"({k['site_density']['implied_tau_k_kane_geometry_range'][0]:.2f} to {k['site_density']['implied_tau_k_kane_geometry_range'][1]:.2f}), "
          "in line with Song 2011 (check 2).", "",
          "## 2. Song 2011: Si depth profile in a 400 um BYU forest", "",
          f"Measured bottom diameter {song['d_bottom_measured_nm']:.0f} nm (48 nm at the top). k_s refitted to the top diameter at every tortuosity.", "",
          "| spacing (nm) | d0 (nm) | order | RMS, tau_k = 1 (nm) | RMS, tau_k = 0.541 (nm) | best tau_k | RMS at best (nm) |",
          "|---|---|---|---|---|---|---|"]
    for r in song["rows"]:
        md.append(f"| {r['spacing_nm']:.0f} | {r['d0_nm']:.0f} | {r['order']:g} | {r['rms_nm_tau1']:.1f} | {r['rms_nm_tau0541']:.1f} | "
                  f"{r['tau_k_best']:.2f}{' (bound)' if r['best_at_bound'] else ''} | {r['rms_nm_best']:.1f} |")
    md += ["", "## 3. BYU 200 um beams at 950 C with C2H4 as the only depositing species", "",
           f"Bulk kinetics from the pre-plateau points (k900 {beam['k900_m_s']:.3g} m/s, Ea {beam['Ea_kJ_mol']:.0f} kJ/mol), no capping precursor; "
           "forest diffusivity divided by tau in both directions.", "",
           "| tau | " + " | ".join(f"{t:.0f} min" for t in beam["times_min"]) + " |", "|---|" + "---|" * len(beam["times_min"]),
           "| measured (kg/m3) | " + " | ".join(f"{x:.0f}" for x in beam["rho_measured"]) + " |"]
    for r in beam["rows"]:
        md.append(f"| {r['tau']:g} | " + " | ".join(f"{x:.0f}" for x in r["rho_model"]) + " |")
    md += ["", f"Run time {out['cpu_s']} s. Command: `python diffusivity_check.py`."]
    (a.out / "diffusivity_check.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
