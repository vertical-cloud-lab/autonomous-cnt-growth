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


def si_forest(H: float, arrangement: str, d_out: float) -> cm.Forest:
    """Forest with the measured density and an effective fiber (tube or bundle) diameter d_out;
    the fiber's skeletal density follows from the measured spacing (n = 1/spacing^2)."""
    n = 1.0 / SI["spacing"] ** 2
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
    rows = []
    for arrangement in ("hex", "random"):
        for d_out in (20e-9, 45e-9):
            for H in (50e-6, 100e-6, 200e-6, 400e-6):
                for kf in (0.5, 1.0, 2.0):
                    f = si_forest(H, arrangement, d_out)
                    p = si_process(kf)
                    nm = cm.Numerics(N=120, grade=40.0, t_end=SI["t_end_s"], n_out=171, rtol=1e-6)
                    t0 = time.time()
                    res = cm.simulate(f, p, nm)
                    s = cm.summarize(f, p, res)
                    rows.append({
                        "arrangement": arrangement, "d_out_nm": d_out * 1e9, "H_um": H * 1e6, "k_factor": kf,
                        "phi0": s["phi0"], "t_seal_min": res.t_seal / 60 if np.isfinite(res.t_seal) else None,
                        "solid_depth_um": solid_depth(f, res, SI["solid_eps"]) * 1e6,
                        "fill_fraction_end": s["fill_fraction_end"],
                        "bottom_to_top_end": s["bottom_to_top_added_density_end"],
                        "coating_needed_nm": (cm.r_closed(f) - f.r0) * 1e9,
                        "cpu_s": round(time.time() - t0, 2)})
    return {"rows": rows}


def case_v1_holes(pitch: float, H: float = 200e-6, d_out: float = 45e-9, arrangement: str = "hex") -> dict:
    """Axisymmetric unit cell around a 3-um vapor-access hole, cell radius = pitch/2 (square or hex
    pitch approximated by an equal-area circle: R = pitch * sqrt(sqrt(3)/(2 pi)) for hex)."""
    R = pitch * math.sqrt(math.sqrt(3.0) / (2.0 * math.pi))
    f = si_forest(H, arrangement, d_out)
    p = si_process(1.0)
    g = c2.Geometry2D(kind="axi", H=H, x_max=R, x_hole=1.5e-6, side="symmetry", Nx=40, Nz=60, grade_z=8.0)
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
    return {"pitch_um": pitch * 1e6, "H_um": H * 1e6, "R_cell_um": R * 1e6, "max_porosity_end": worst,
            "porosity_bottom_mid_end": float(eps_end[0, mid]), "nfev": nfev,
            "filled_top_to_bottom": bool(worst <= 0.15)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--pitches-um", type=float, nargs="*", default=[10.0, 20.0, 40.0])
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    v1 = case_v1()
    holes = [case_v1_holes(pp * 1e-6) for pp in a.pitches_um]
    out = {"V1_si_lpcvd_no_holes": v1, "V1_si_lpcvd_holes": holes, "inputs": SI, "cpu_s": round(time.time() - t0, 1)}
    (a.out / "validate_published.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
