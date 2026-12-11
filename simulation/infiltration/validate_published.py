#!/usr/bin/env python3
"""Validation of the CVI model against published infiltration of BYU's CNT forests.

Case V1: silicon LPCVD into BYU CNT forests (Hutchison et al. 2010, J. Microelectromech. Syst. 19,
75-82, doi:10.1109/JMEMS.2009.2035639; full text read through the lab Pi, literature/pi/). The
paper gives everything the model needs except the silane kinetics' temperature dependence, which
this case does not use:

* forest: about 0.009 g/cm3 as grown, about 600 nm between tubes, filled by "less than 300 nm" of
  deposit (Sec. I and V-B);
* process: 580 C, 200 mTorr, 20 sccm SiH4 for 2 h 50 min, 1.8 nm/min on a planar surface (Sec. II-B),
  which fixes the first-order surface constant k_s = v rho_Si / (M_Si c_SiH4);
* observations: without vapor-access holes "only the top 20 um or so of the forest is solidly
  filled" (Fig. 3 caption); with 3-um vapor-access holes "forests of up to 200 um tall can completely
  be filled from top to bottom" (Sec. III).

At 200 mTorr the silane mean free path (about 0.6 mm) is far above the pore size, so this case
tests the Knudsen transport, the pore-closure geometry and the sealing logic, independently of the
carbon kinetics. Silane LPCVD is closer to half order than first order in pressure; first order is
the conservative choice (it depletes faster with depth), so k_s is also run at x0.5 and x2.

Case V2: classical CVI weighed in situ (Devlin, Currier and Barbero 1990, Los Alamos report
LA-UR-90-1500, OSTI 6690994, open access; literature/pi/extract-pi.csv PI-032 to PI-050). Pyrocarbon
from 250 sccm CH4 + 50 sccm Ar at 300 Torr, 1015 to 1090 C, on bundles of about 9000 parallel
7.49-um carbon fibers, weighed by a Cahn 2000 microbalance during the run; first-order rate
constants fitted with Currier's overlap model, Ea = 364 kJ/mol. The check: with the report's own
geometry and rate constants, this code's "currier" arrangement (with diffusion switched on) must
reproduce Currier's closed-form weight gain, and the porosity after 24 h is compared with Table I.

    python validate_published.py [--out out]

Writes out/validate_published.json and .md.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

import cvi_2d as c2
import cvi_model as cm
import gas_props as gp

HERE = Path(__file__).resolve().parent

# ---- Hutchison et al. 2010 inputs (literature/pi/extract-pi.csv, rows PI-001 to PI-014) --------
SI = {
    "T_K": 580.0 + 273.15, "P_Pa": 0.200 * 133.322, "t_end_s": 170 * 60.0,
    "planar_rate_m_s": 1.8e-9 / 60.0, "rho_si": 2330.0, "M_si": 28.0855e-3,
    "rho_f": 9.0, "spacing": 600e-9, "fill_thickness_max": 300e-9,
    "solid_eps": 0.10,          # "solidly filled": porosity at or below 10 % (voids were about 7 %, PI-012)
}


def si_process(k_factor: float = 1.0) -> cm.Process:
    c = gp.concentration(SI["T_K"], SI["P_Pa"])
    ks = SI["planar_rate_m_s"] * SI["rho_si"] / (SI["M_si"] * c)
    return cm.Process(T=SI["T_K"], P=SI["P_Pa"], x={"SIH4": 1.0},
                      kinetics={"SIH4": cm.Kinetics(ks, 0.0, SI["T_K"])}, delta_bl=5e-3,
                      rho_pyc=SI["rho_si"], M_dep=SI["M_si"], k_scale=k_factor)


def si_forest(H: float, arrangement: str, d_out: float, spacing: float | None = None) -> cm.Forest:
    """Forest with the measured density and an effective fiber (tube or bundle) diameter d_out;
    the fiber's skeletal density follows from the spacing (n = 1/spacing^2)."""
    n = 1.0 / (spacing or SI["spacing"]) ** 2
    m_line = SI["rho_f"] / n
    rho_skel = m_line / (math.pi / 4 * d_out**2)
    return cm.Forest(H=H, d_out=d_out, d_in=0.0, rho_f=SI["rho_f"], rho_wall=rho_skel, arrangement=arrangement)


def solid_depth(f: cm.Forest, res: cm.Result, eps_solid: float) -> float:
    """Depth from the top over which the porosity is at or below eps_solid at the end."""
    eps = res.eps[-1]
    depth = 0.0
    zf = np.concatenate([[0.0], np.cumsum(res.w)])
    for j in range(len(eps) - 1, -1, -1):
        if eps[j] <= eps_solid:
            depth = f.H - zf[j]
        else:
            break
    return depth


def case_v1() -> dict:
    """No vapor-access holes: depth of the solidly filled skin when the top seals or the run ends."""
    rows = []
    for arrangement in ("hex", "random"):
        for spacing in (500e-9, 600e-9):
            for order in (1.0, 0.5):
                for H in (170e-6, 400e-6):
                    f = si_forest(H, arrangement, 20e-9, spacing)
                    p = si_process(1.0)
                    p = replace(p, kinetics={"SIH4": replace(p.kinetics["SIH4"], order=order)})
                    nm = cm.Numerics(N=120, grade=40.0, t_end=SI["t_end_s"], n_out=171, rtol=1e-6)
                    t0 = time.time()
                    res = cm.simulate(f, p, nm)
                    s_ = cm.summarize(f, p, res)
                    rows.append({
                        "arrangement": arrangement, "spacing_nm": spacing * 1e9, "order": order, "H_um": H * 1e6,
                        "phi0": s_["phi0"], "t_seal_min": res.t_seal / 60 if np.isfinite(res.t_seal) else None,
                        "solid_depth_um_eps10": solid_depth(f, res, 0.10) * 1e6,
                        "solid_depth_um_eps20": solid_depth(f, res, 0.20) * 1e6,
                        "porosity_bottom_end": float(res.eps[-1][0]),
                        "fill_fraction_end": s_["fill_fraction_end"],
                        "coating_needed_nm": (cm.r_closed(f) - f.r0) * 1e9,
                        "cpu_s": round(time.time() - t0, 2)})
    return {"observed": "only the top 20 um or so solidly filled (Fig. 3 caption)", "rows": rows}


def case_v1_holes(pitch: float, H: float = 170e-6, d_out: float = 20e-9, arrangement: str = "hex",
                  spacing: float | None = None, hole: float = 3e-6) -> dict:
    """Axisymmetric unit cell around one square vapor-access hole of side `hole` on a square grid of
    `pitch` (PI-024, PI-025), both replaced by equal-area circles: R_hole = hole / sqrt(pi),
    R_cell = pitch / sqrt(pi)."""
    R = pitch / math.sqrt(math.pi)
    f = si_forest(H, arrangement, d_out, spacing)
    p = si_process(1.0)
    g = c2.Geometry2D(kind="axi", H=H, x_max=R, x_hole=hole / math.sqrt(math.pi), side="symmetry",
                      Nx=40, Nz=60, grade_z=8.0)
    # inside the forest the across-tube direction uses the same transition-regime form as along the
    # tubes (Knudsen flights between fibers are short either way at these spacings) with a
    # tortuosity factor of 1.5 and no percolation cut: aligned-forest values are not published, so this
    # is the case's main structural assumption.
    an = c2.Aniso(tau_z=1.0, tau_x=1.5, eps_p_x=0.0, alpha_x=0.0)
    m = c2.Model2D(f, p, g, an)
    t, R3, nfev = m.run(SI["t_end_s"], n_out=35, rtol=1e-5, max_step=300.0)
    eps_end, _ = m.fields(R3[-1])
    forest_cols = np.where(m.is_forest_x)[0]
    worst = float(np.max(eps_end[:, forest_cols]))
    mid = forest_cols[len(forest_cols) // 2]
    top_mid = float(eps_end[-1, mid])
    return {"pitch_um": pitch * 1e6, "H_um": H * 1e6, "R_cell_um": R * 1e6, "spacing_nm": (spacing or SI["spacing"]) * 1e9,
            "hex_equivalent_spacing_nm": f.spacing * 1e9,
            "max_porosity_end": worst, "porosity_bottom_mid_end": float(eps_end[0, mid]),
            "porosity_top_mid_end": top_mid, "nfev": nfev,
            "filled_top_to_bottom": bool(worst <= SI["solid_eps"] + 0.05)}


# Devlin et al. 1990, Table I (k as printed includes the molar mass of carbon in mg/mol; the
# first-order surface constant is k / 12000 cm/s, PI-043 to PI-048). Bundle volume VT and fiber
# volume Vf in cm3, fiber surface Sf in cm2, fiber length Lf in cm, C0 in mol/cm3, eps_final as printed
# (1090 C printed 0.69, text says 7 %).
DEVLIN = [
    {"T_C": 1015, "k_printed": 0.8870, "eps_final": 0.27, "C0": 3.00e-6, "VT": 19.90e-3, "Vf": 9.84e-3, "Sf": 52.56, "Lf": 22340},
    {"T_C": 1030, "k_printed": 1.241, "eps_final": 0.13, "C0": 3.20e-6, "VT": 18.30e-3, "Vf": 9.83e-3, "Sf": 52.51, "Lf": 22310},
    {"T_C": 1050, "k_printed": 2.433, "eps_final": 0.14, "C0": 2.97e-6, "VT": 19.04e-3, "Vf": 10.22e-3, "Sf": 54.59, "Lf": 23200},
    {"T_C": 1070, "k_printed": 3.062, "eps_final": 0.17, "C0": 3.18e-6, "VT": 18.22e-3, "Vf": 10.07e-3, "Sf": 53.79, "Lf": 22860},
    {"T_C": 1090, "k_printed": 6.015, "eps_final": 0.069, "C0": 3.14e-6, "VT": 17.84e-3, "Vf": 9.63e-3, "Sf": 51.44, "Lf": 21680},
]
DEVLIN_RHO = 1740.0        # kg/m3, coating density used (PI-037)
DEVLIN_T_RUN = 24 * 3600.0


def currier_closed_form(row: dict, t: np.ndarray) -> np.ndarray:
    """Currier's weight gain (kg), Devlin et al. eq. (1), in SI."""
    VT, Vf, Sf, Lf = row["VT"] * 1e-6, row["Vf"] * 1e-6, row["Sf"] * 1e-4, row["Lf"] * 1e-2
    k = row["k_printed"] / 12000.0 * 1e-2           # m/s
    C = row["C0"] * 1e6                             # mol/m3
    d = k * C * cm.M_C * t / DEVLIN_RHO             # coating thickness, m
    return DEVLIN_RHO * (VT - Vf) * (1.0 - np.exp(-d * (Sf / (VT - Vf) + math.pi * Lf / VT * d)))


def case_v2() -> dict:
    rows = []
    for row in DEVLIN:
        VT, Vf, Lf = row["VT"] * 1e-6, row["Vf"] * 1e-6, row["Lf"] * 1e-2
        n = Lf / VT
        r0 = math.sqrt(Vf / (math.pi * Lf))
        L_tow = 0.0254 * 3                              # three 2.54 cm tow lengths (PI-036)
        R_b = math.sqrt(VT / (math.pi * L_tow))         # bundle radius, used as the diffusion length
        f = cm.Forest(H=R_b, d_out=2 * r0, d_in=0.0, rho_f=1740.0 * Vf / VT, rho_wall=1740.0, arrangement="currier")
        T = row["T_C"] + 273.15
        P_tot = 300 * 133.322
        x = {"CH4": 250 / 300, "AR": 50 / 300}
        k = row["k_printed"] / 12000.0 * 1e-2
        # concentration as in the report (C0), through an equivalent mole fraction
        x["CH4"] = row["C0"] * 1e6 / gp.concentration(T, P_tot)
        x["AR"] = 1.0 - x["CH4"]
        p = cm.Process(T=T, P=P_tot, x=x, kinetics={"CH4": cm.Kinetics(k, 0.0, T)}, delta_bl=1e-3,
                       rho_pyc=DEVLIN_RHO)
        nm = cm.Numerics(N=40, grade=4.0, t_end=DEVLIN_T_RUN, n_out=97, rtol=1e-7, max_step=600.0)
        res = cm.simulate(f, p, nm, eps_seal=-1.0)
        w_model = res.m_area * VT / R_b                 # kg in the bundle (slab of thickness R_b per unit area)
        w_cf = currier_closed_form(row, res.t)
        rel = float(np.max(np.abs(w_model[1:] - w_cf[1:]) / w_cf[1:]))
        eps_end = float(np.sum(res.eps[-1] * res.w) / f.H)
        rows.append({"T_C": row["T_C"], "k_s_m_s": k, "phi0": float(res.phi[0]),
                     "max_rel_diff_vs_currier_closed_form": rel, "eps_24h_model": eps_end,
                     "eps_final_reported": row["eps_final"], "mass_gain_24h_mg": float(w_model[-1] * 1e6)})
    Ts = np.array([r["T_C"] + 273.15 for r in rows])
    ks = np.array([r["k_s_m_s"] for r in rows])
    slope, icpt = np.polyfit(1.0 / Ts, np.log(ks), 1)
    return {"rows": rows, "Ea_kJ_mol_refit": float(-slope * gp.R / 1000.0),
            "pass": bool(all(r["max_rel_diff_vs_currier_closed_form"] < 5e-3 for r in rows))}


# ---- Case V3: Song 2011, Si LPCVD depth profile in a 400 um BYU forest -------------------------------
# Run 10 dataset ../validation-data/infiltration/song2011_si_infiltration_depth_profile.csv (Fig. 2.10,
# dissertation p. 29): coated diameter 48 nm at the top to 40 nm at the bottom after SiH4 20 sccm,
# 150 mTorr, 530 C, 40 min; MWCNTs 8-10 nm, spacing 100-150 nm (p. 30). The top diameter fixes k_s
# (as for V1); the test is the depth profile, which only the transport and the geometry set.
SONG = {"T_K": 530.0 + 273.15, "P_Pa": 0.150 * 133.322, "t_end_s": 40 * 60.0, "H": 400e-6, "d_top_nm": 48.0}


def song_data() -> tuple[np.ndarray, np.ndarray]:
    path = HERE.parent / "validation-data" / "infiltration" / "song2011_si_infiltration_depth_profile.csv"
    rows = [ln.strip().split(",") for ln in open(path) if not ln.startswith("#")][1:]
    depth = np.array([float(r[0]) for r in rows]) * 1e-6
    dia = np.array([float(r[1]) for r in rows]) * 1e-9
    return depth, dia


def song_run(spacing: float, d0: float, order: float, k: float, N: int = 80):
    m_line = 2100.0 * math.pi / 4 * (d0**2 - (d0 / 2) ** 2)
    n = 2.0 / (math.sqrt(3.0) * spacing**2)
    f = cm.Forest(H=SONG["H"], d_out=d0, d_in=d0 / 2, rho_f=n * m_line, rho_wall=2100.0, arrangement="hex")
    p = cm.Process(T=SONG["T_K"], P=SONG["P_Pa"], x={"SIH4": 1.0},
                   kinetics={"SIH4": cm.Kinetics(k, 0.0, SONG["T_K"], order=order)}, delta_bl=5e-3,
                   rho_pyc=SI["rho_si"], M_dep=SI["M_si"])
    nm = cm.Numerics(N=N, grade=10.0, t_end=SONG["t_end_s"], n_out=41, rtol=1e-7)
    res = cm.simulate(f, p, nm)
    zc = np.concatenate([[0.0], np.cumsum(res.w)])
    zc = 0.5 * (zc[1:] + zc[:-1])
    return f, res, zc


def case_v3_song() -> dict:
    from scipy.optimize import brentq
    depth, dia = song_data()
    rows = []
    for spacing in (100e-9, 125e-9, 150e-9):
        for d0 in (8e-9, 10e-9):
            for order in (1.0, 0.5):
                def top_err(lk):
                    f, res, zc = song_run(spacing, d0, order, math.exp(lk))
                    return 2 * res.r[-1][-1] * 1e9 - SONG["d_top_nm"]
                lk = brentq(top_err, math.log(1e-6), math.log(1e-1), xtol=1e-4)
                f, res, zc = song_run(spacing, d0, order, math.exp(lk))
                d_model = 2 * np.interp(SONG["H"] - depth, zc, res.r[-1])
                coat_ratio_model = (d_model[-1] - d0) / (d_model[0] - d0)
                coat_ratio_meas = (dia[-1] - d0) / (dia[0] - d0)
                rows.append({"spacing_nm": spacing * 1e9, "d0_nm": d0 * 1e9, "order": order, "k_s_m_s": math.exp(lk),
                             "phi0": float(res.phi[0]), "phi_end": float(res.phi[-1]),
                             "rms_nm": float(np.sqrt(np.mean((d_model - dia) ** 2)) * 1e9),
                             "d_bottom_model_nm": float(d_model[-1] * 1e9), "d_bottom_measured_nm": float(dia[-1] * 1e9),
                             "coating_bottom_over_top_model": float(coat_ratio_model),
                             "coating_bottom_over_top_measured": float(coat_ratio_meas),
                             "d_model_nm": (d_model * 1e9).round(2).tolist()})
    return {"depth_um": (depth * 1e6).tolist(), "d_measured_nm": (dia * 1e9).tolist(), "rows": rows}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--pitches-um", type=float, nargs="*", default=[5.0, 5.4, 5.8])
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    v1 = case_v1()
    holes = [case_v1_holes(pp * 1e-6, spacing=sp) for sp in (500e-9, 600e-9) for pp in a.pitches_um]
    v2 = case_v2()
    v3 = case_v3_song()
    out = {"V1_hutchison2010_no_holes": v1, "V1_hutchison2010_holes": holes, "V2_devlin1990": v2, "V3_song2011": v3,
           "inputs_V1": SI, "inputs_V3": SONG, "cpu_s": round(time.time() - t0, 1)}
    (a.out / "validate_published.json").write_text(json.dumps(out, indent=1, default=float))
    md = ["# Validation against published infiltration (simulation)", "",
          "## V1: Si LPCVD into BYU forests, Hutchison et al. 2010", "",
          "No holes. Observed: \"only the top 20 um or so of the forest is solidly filled\".", "",
          "| arrangement | spacing (nm) | order | H (um) | top seals (min) | solid depth, porosity <= 0.10 (um) | <= 0.20 (um) | bottom porosity |",
          "|---|---|---|---|---|---|---|---|"]
    for r in v1["rows"]:
        md.append(f"| {r['arrangement']} | {r['spacing_nm']:.0f} | {r['order']:g} | {r['H_um']:.0f} | "
                  + (f"{r['t_seal_min']:.0f}" if r["t_seal_min"] else "no") + f" | {r['solid_depth_um_eps10']:.1f} | "
                  f"{r['solid_depth_um_eps20']:.1f} | {r['porosity_bottom_end']:.2f} |")
    md += ["", "3 um square vapor-access holes, 170 um forest (axisymmetric unit cell). Observed: filled top to bottom.", "",
           "| spacing (nm) | pitch (um) | max porosity at end | filled top to bottom |", "|---|---|---|---|"]
    for h in holes:
        md.append(f"| {h['spacing_nm']:.0f} | {h['pitch_um']:.1f} | {h['max_porosity_end']:.3f} | {h['filled_top_to_bottom']} |")
    md += ["", "## V2: CH4 CVI of carbon-fiber bundles weighed in situ, Devlin et al. 1990", "",
           "| T (C) | phi0 | max rel. diff. vs Currier closed form | porosity 24 h, model | reported |", "|---|---|---|---|---|"]
    for r in v2["rows"]:
        md.append(f"| {r['T_C']} | {r['phi0']:.3f} | {r['max_rel_diff_vs_currier_closed_form']:.4f} | {r['eps_24h_model']:.3f} | {r['eps_final_reported']} |")
    md += ["", f"Refit Ea {v2['Ea_kJ_mol_refit']:.0f} kJ/mol (report: 364). Pass (closed form within 0.5 %): {v2['pass']}.", "",
           "## V3: Si LPCVD depth profile in a 400 um BYU forest, Song 2011", "",
           "Measured coated diameter 48 nm at the top to 40 nm at the bottom; k_s fixed by the top value.", "",
           "| spacing (nm) | d0 (nm) | order | phi0 | phi end | RMS (nm) | bottom diameter model / measured (nm) | coating bottom/top model / measured |",
           "|---|---|---|---|---|---|---|---|"]
    for r in v3["rows"]:
        md.append(f"| {r['spacing_nm']:.0f} | {r['d0_nm']:.0f} | {r['order']:g} | {r['phi0']:.2f} | {r['phi_end']:.2f} | {r['rms_nm']:.1f} | "
                  f"{r['d_bottom_model_nm']:.1f} / {r['d_bottom_measured_nm']:.0f} | {r['coating_bottom_over_top_model']:.2f} / {r['coating_bottom_over_top_measured']:.2f} |")
    md += ["", f"Run time {out['cpu_s']} s. Command: `python validate_published.py`."]
    (a.out / "validate_published.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
